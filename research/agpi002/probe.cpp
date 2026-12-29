// Inference only, llama.cpp b6062. Each input line gets a clean context.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <iomanip>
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
    Tokens ids;
    for (string d: {"0","1","2","3","4","5","6","7","8","9"}) {
        auto t=tokenize(d);
        require(t.size()==1);
        ids.push_back(t.front());
    }
    string line;
    while (getline(cin,line)) {
        // First byte requests either a free first line or digit logits alone.
        require(!line.empty());
        bool generate = line.front() == '1';
        line.erase(0, 1);
        replace(line.begin(),line.end(),'~','\n');
        auto t=tokenize(line);
        llama_memory_clear(mem,true);
        require(llama_decode(ctx,llama_batch_get_one(t.data(),t.size()))==0);
        llama_synchronize(ctx);
        require(llama_memory_seq_pos_max(mem,0)==(int)t.size()-1);
        float *scores=llama_get_logits_ith(ctx,-1);
        require(scores);
        for (auto id: ids) {
            require(isfinite(scores[id]));
            cout << lround(1000000.0*scores[id]) << " ";
        }
        cout << "h";
        for (int step=0; generate && step<40; ++step) {
            int n = llama_vocab_n_tokens(vocab);
            require(all_of(scores, scores+n, [](float x){return isfinite(x);}));
            llama_token next = max_element(scores, scores+n) - scores;
            if (llama_vocab_is_eog(vocab,next)) break;
            char buf[4096];
            int len = llama_token_to_piece(vocab,next,buf,sizeof(buf),0,false);
            require(len>=0);
            for (int j=0;j<len;++j)
                cout << hex << setw(2) << setfill('0') << int((unsigned char)buf[j]);
            cout << dec;
            if (find(buf,buf+len,'\n') != buf+len || step==39) break;
            require(llama_decode(ctx,llama_batch_get_one(&next,1))==0);
            llama_synchronize(ctx);
            scores=llama_get_logits_ith(ctx,-1);
            require(scores);
        }
        cout << endl;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
