// Inference only, llama.cpp b6062. Each probe is a branch, never a demonstration.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Tokens = vector<llama_token>;
using State = vector<uint8_t>;
#define require(x) do { if (!(x)) throw runtime_error("failed " #x); } while (0)

int main(int argc, char **argv) {
    require(argc == 2);
    require(getenv("GGML_DIR"));
    ggml_backend_load_all_from_path(getenv("GGML_DIR"));
    llama_backend_init();
    auto model = llama_model_load_from_file(argv[1], llama_model_default_params());
    require(model);
    auto par = llama_context_default_params();
    par.n_ctx=512; par.n_batch=256; par.n_ubatch=256;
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
    for (string d: {"1","2","3"}) {
        auto t=tokenize(d);
        require(t.size()==1);
        ids.push_back(t.front());
    }
    auto save=[&]() {
        State b(llama_state_seq_get_size(ctx,0));
        require(!b.empty() && llama_state_seq_get_data(ctx,b.data(),b.size(),0)==b.size());
        return b;
    };
    auto restore=[&](const State &b) {
        llama_memory_clear(mem,true);
        require(llama_state_seq_set_data(ctx,b.data(),b.size(),0)==b.size());
    };
    auto feed=[&](Tokens t,int start) {
        vector<llama_pos> pos;
        for (size_t i=0;i<t.size();i++) pos.push_back(start+i);
        auto batch=llama_batch_get_one(t.data(),t.size());
        batch.pos=pos.data();
        require(llama_decode(ctx,batch)==0);
        llama_synchronize(ctx);
        require(llama_memory_seq_pos_max(mem,0)==start+(int)t.size()-1);
    };
    auto add=[](Tokens &a,const Tokens &b){a.insert(a.end(),b.begin(),b.end());};
    string line;
    while (getline(cin,line)) {
        replace(line.begin(),line.end(),'~','\n');
        istringstream input(line);
        string field;
        vector<Tokens> v;
        while(getline(input,field,'|')) {
            if (v.empty() || v.size()==4) v.push_back(tokenize(field));
            else {
                Tokens row;
                for (char c: field) {
                    auto t=tokenize(string(1,c));
                    require(t.size()==1);
                    add(row,t);
                }
                v.push_back(row);
            }
        }
        require(v.size()==8);
        auto &bridge=v[4], &query=v[5], &sham=v[6], &shorter=v[7];
        Tokens longer;
        for (int i=0;i<3;i++) add(longer,shorter);
        require(sham.size()==shorter.size());
        for (auto idx: {4,5,6,7}) for (auto id: ids)
            require(find(v[idx].begin(),v[idx].end(),id)==v[idx].end());
        vector<long> scores;
        auto read=[&](Tokens t,int pos) {
            add(t,query);
            feed(t,pos);
            auto logits=llama_get_logits_ith(ctx,-1);
            require(logits);
            for (auto id: ids) {
                require(isfinite(logits[id]));
                scores.push_back(lround(1000000.0*logits[id]));
            }
        };
        llama_memory_clear(mem,true);
        Tokens hist=v[0]; add(hist,v[1]); add(hist,v[2]);
        feed(hist,0);
        State a=save();
        read({},hist.size());
        restore(a);
        feed(v[3],hist.size());
        int cut=hist.size()+v[3].size();
        State b=save();
        read({},cut);
        restore(b);
        feed(bridge,cut);
        int end=cut+bridge.size();
        require(llama_memory_seq_rm(mem,0,0,cut));
        auto audit=[&]() {
            require(llama_memory_seq_pos_min(mem,0)==cut &&
                    llama_memory_seq_pos_max(mem,0)==end-1);
        };
        audit();
        auto branches=[&](const State &snap) {
            for (auto t: {Tokens{},sham,shorter,longer}) {
                restore(snap);
                audit();
                read(t,end);
            }
        };
        // Only the neutral positions survive serialization. Zero the backing memory
        // before every restore. Reset recomputes the same tokens at the same positions.
        branches(save());
        llama_memory_clear(mem,true);
        feed(bridge,cut);
        audit();
        branches(save());
        cout<<cut<<" "<<bridge.size()<<" "<<sham.size()<<" "<<shorter.size()<<" "<<longer.size();
        for (auto n: scores) cout<<" "<<n;
        cout<<endl;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
