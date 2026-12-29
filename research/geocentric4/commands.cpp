// Inference only, llama.cpp b6062. Each input line gets a clean context.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Tokens = vector<llama_token>;
#define require(x) do { if (!(x)) throw runtime_error("failed " #x); } while (0)

int main(int argc, char **argv) {
    require(argc == 2);
    require(getenv("GGML_DIR"));
    ggml_backend_load_all_from_path(getenv("GGML_DIR"));
    llama_backend_init();
    auto model = llama_model_load_from_file(argv[1], llama_model_default_params());
    require(model);
    auto par = llama_context_default_params();
    par.n_seq_max=1; par.n_ctx=512; par.n_batch=256; par.n_ubatch=256;
    par.n_threads=4; par.n_threads_batch=4;
    par.embeddings=true; par.pooling_type=LLAMA_POOLING_TYPE_NONE;
    auto ctx=llama_init_from_model(model,par);
    require(ctx);
    auto mem=llama_get_memory(ctx);
    auto vocab=llama_model_get_vocab(model);
    auto tokenize=[&](string s) {
        Tokens t(256);
        int n=llama_tokenize(vocab,s.data(),s.size(),t.data(),256,false,false);
        require(n>0 && n<=256);
        t.resize(n);
        return t;
    };
    // Typed mode masks only the syntax of this phase. No transcript,
    // candidate set, chosen site, answer key or world enters the mask.
    vector<Tokens> probes, claims;
    for (string s: {"north","east","west"}) probes.push_back(tokenize(" probe "+s));
    for (string s: {"red","blue","green","gold"}) claims.push_back(tokenize(" claim "+s));
    // One latent slot replaces itself. The original prefix stays in memory.
    // Only the suffix used for scoring can see this slot. Its KV is then removed.
    const int dim=llama_model_n_embd(model);
    using State=vector<float>;
    auto norm=[&](State x) {
        double sum=0;
        for (double v:x) sum+=v*v;
        double rms=sqrt(sum/dim);
        require(isfinite(rms) && rms>0);
        for (float &v:x) v/=rms;
        return x;
    };
    auto state=[&]() {
        auto x=llama_get_embeddings_ith(ctx,-1);
        require(x);
        return norm(State(x,x+dim));
    };
    auto run=[&](llama_batch b,int n) {
        require(!llama_decode(ctx,b));
        llama_synchronize(ctx);
        require(llama_memory_seq_pos_max(mem,0)==n-1);
    };
    auto trim=[&](int n) {require(llama_memory_seq_rm(mem,0,n,-1));};
    string line;
    while (getline(cin,line)) {
        replace(line.begin(),line.end(),'~','\n');
        require(!line.empty() && (line[0]=='p' || line[0]=='c'));
        const auto &legal=line[0]=='p'?probes:claims;
        line.erase(0,1);
        size_t cut=line.find('|');
        require(cut!=string::npos);
        auto pre=tokenize(line.substr(0,cut)), post=tokenize(line.substr(cut+1));
        int n=pre.size();
        llama_memory_clear(mem,true);
        run(llama_batch_get_one(pre.data(),n),n);
        State anchor=state();
        auto readout=[&](int start) {
            for (bool typed:{false,true}) {
                run(llama_batch_get_one(post.data(),post.size()),start+post.size());
                string output;
                Tokens prefix;
                char stop='t';
                for (int step=0;step<12;step++) {
                    const float *z=llama_get_logits_ith(ctx,-1);
                    int size=llama_vocab_n_tokens(vocab);
                    require(z && all_of(z,z+size,[](float v){return isfinite(v);}));
                    llama_token next=-1;
                    if (!typed) next=max_element(z,z+size)-z;
                    else {
                        for (auto &cmd:legal) {
                            if (cmd.size()<=prefix.size() ||
                                !equal(prefix.begin(),prefix.end(),cmd.begin())) continue;
                            auto tok=cmd[prefix.size()];
                            if (next<0 || z[tok]>z[next] || (z[tok]==z[next] && tok<next)) next=tok;
                        }
                        require(next>=0);
                    }
                    if (llama_vocab_is_eog(vocab,next)) {stop='e'; break;}
                    char buf[4096];
                    int len=llama_token_to_piece(vocab,next,buf,sizeof(buf),0,false);
                    require(len>=0);
                    output.append(buf,len);
                    prefix.push_back(next);
                    auto nl=output.find('\n');
                    if (nl!=string::npos) {output.resize(nl); stop='n'; break;}
                    if (typed && find(legal.begin(),legal.end(),prefix)!=legal.end()) {
                        stop='g'; break;
                    }
                    if (step<11) run(llama_batch_get_one(&next,1),start+post.size()+step+1);
                }
                require(!typed || stop=='g');
                cout << stop;
                for (unsigned char c:output) cout << "0123456789abcdef"[c>>4] << "0123456789abcdef"[c&15];
                cout << " ";
                trim(start);
            }
        };
        readout(n);
        State h=anchor;
        for (int k=1;k<=4;k++) {
            for (int i=0;i<dim;i++) h[i]+=anchor[i];
            h=norm(h);
            for (float &v:h) v*=0.02f;
            llama_batch b{};
            b.n_tokens=1;
            b.embd=h.data();
            run(b,n+1);
            h=state();
            if (k==4) readout(n+1);
            trim(n);
        }
        cout << endl;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
