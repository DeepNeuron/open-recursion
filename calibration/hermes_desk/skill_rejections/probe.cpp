// Inference only, llama.cpp b6062. Each probe is a branch, never a demonstration.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <limits>
#include <sstream>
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
    for (string d: {"1","2","3","4"}) {
        auto t=tokenize(d);
        require(t.size()==1);
        ids.push_back(t.front());
    }
    auto chars=[&](const string &s) {
        Tokens out;
        for (char c: s) {
            auto part=tokenize(string(1,c));
            require(part.size()==1);
            out.push_back(part.front());
        }
        return out;
    };
    auto add=[](Tokens &x,const Tokens &y){x.insert(x.end(),y.begin(),y.end());};
    using Scores=vector<long>;
    auto read=[&](int at) {
        float *logits=llama_get_logits_ith(ctx,at);
        require(logits);
        Scores out;
        for (int id: ids) {
            require(isfinite(logits[id]));
            out.push_back(lround(1000000.0*logits[id]));
        }
        return out;
    };
    auto feed=[&](Tokens t) {
        auto b=llama_batch_get_one(t.data(),t.size());
        require(llama_decode(ctx,b)==0);
        llama_synchronize(ctx);
        require(llama_memory_seq_pos_max(mem,0)==(int)t.size()-1);
    };
    auto menu=[&](string digits, const Tokens &q) {
        Tokens out=tokenize("Allowed:");
        for (char d: digits) add(out,chars(string(" ")+d));
        add(out,chars("\n"));
        add(out,q);
        return out;
    };
    auto probe=[&](int pos, Tokens t) {
        auto b=llama_batch_get_one(t.data(),t.size());
        vector<llama_pos> positions;
        for (size_t i=0;i<t.size();i++) positions.push_back(pos+i);
        b.pos=positions.data();
        require(llama_memory_seq_pos_max(mem,0)==pos-1);
        require(llama_decode(ctx,b)==0);
        llama_synchronize(ctx);
        auto scores=read(-1);
        require(llama_memory_seq_rm(mem,0,pos,-1));
        require(llama_memory_seq_pos_max(mem,0)==pos-1);
        return scores;
    };
    auto isolated=[&](const Tokens &base, const Tokens &q) {
        llama_memory_clear(mem,true);
        feed(base);
        return probe(base.size(),q);
    };
    string line;
    while (getline(cin,line)) {
        replace(line.begin(),line.end(),'~','\n');
        istringstream input(line);
        string intro,rows,key;
        getline(input,intro,'|'); getline(input,rows,'|'); getline(input,key,'|');
        Tokens base=tokenize(intro), q=chars(key);
        add(base,chars(rows));
        require(rows.size()==32 && q.size()==2);
        auto initial=isolated(base,q);
        auto repeat=isolated(base,q);
        // Repeatedly remove the highest scoring digit without changing the context.
        auto masked=initial;
        string order;
        for (int j=0;j<4;j++) {
            auto it=max_element(masked.begin(),masked.end());
            order+=char('1'+(it-masked.begin()));
            *it=numeric_limits<long>::lowest();
        }
        string abc="1234";
        abc.erase(abc.find(order[0]),1);
        vector<string> options={"1234","4321"};
        for (int i=0;i<3;i++) for (int j=i+1;j<3;j++) {
            options.push_back(string{abc[i],abc[j]});
            options.push_back(string{abc[j],abc[i]});
        }
        options.push_back(abc);
        options.push_back(string(abc.rbegin(),abc.rend()));
        // Only the history is shared. Evict every continuation before the next.
        vector<Scores> out={initial,repeat};
        for (const auto &digits: options)
            out.push_back(probe(base.size(),menu(digits,q)));
        out.push_back(isolated(base,menu(options[2],q)));
        cout<<base.size()<<" "<<order;
        for (auto &v:out) for (long u:v) cout<<" "<<u;
        cout<<endl;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
