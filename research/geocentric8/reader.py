"""Specialize the Part IV decoder for three separate suffixes at one prefix."""
from pathlib import Path

s = Path("research/geocentric4/commands.cpp").read_text()


def substitute(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError("Part IV reader changed")
    s = s.replace(old, new)


substitute("Tokens t(256);", "Tokens t(480);")
substitute("t.data(),256,false", "t.data(),480,false")
substitute("n<=256", "n<=480")
substitute("par.n_batch=256", "par.n_batch=480")
s = s[:s.index("    vector<Tokens> probes")] + '''
    vector<vector<Tokens>> sets(3);
    for (string w: {"known","test","blocked"}) sets[0].push_back(tokenize(" "+w));
    for (string w: {"north","east","west","stop"}) sets[1].push_back(tokenize(" "+w));
    for (string w: {"present","absent","unknown"}) sets[2].push_back(tokenize(" "+w));
''' + s[s.index("    // One latent slot"):]
s = s[:s.index("        require(!line.empty()")] + '''
        vector<Tokens> parts;
        for (size_t j=0;;) {
            size_t end=line.find('|',j);
            parts.push_back(tokenize(line.substr(j,end-j)));
            if (end==string::npos) break;
            j=end+1;
        }
        require(parts.size()==4);
        auto &pre=parts[0];
        require(pre.size()+12+1+max({parts[1].size(),parts[2].size(),parts[3].size()})<=512);
''' + s[s.index("        int n=pre.size()"):]
substitute("for (bool typed:{false,true}) {", """for (size_t i=0;i<3;i++) {
                const bool typed=true;
                const auto &legal=sets[i];
                auto &post=parts[1+i];""")
print(s)
