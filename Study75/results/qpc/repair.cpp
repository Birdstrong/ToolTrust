#define NOMINMAX
#include <windows.h>
// Study 75. Integer capacities, persistent page identifiers, bipartite graph.
// Methods return in-memory handles to the cover and its equal-value dual.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <numeric>
#include <random>
#include <stdexcept>
#include <cstdint>
using namespace std;
using I=long long;
struct Edge{int l,r;};
struct Batch{vector<int> off,on;vector<pair<int,int>> price;};
struct Trace{int n,m;vector<Edge> edges;vector<Batch> steps;};
struct Engine{
 const Trace& g;
 int n,m;
 vector<vector<int>> adj;
 vector<int> cap,load,f,mark,visit,prev,dist,it,ip,jp;
 vector<unsigned char> chosen,active;
 vector<int> dirty,comp,que;
 I cost=0,flow=0;
 int stamp=0,seq=0,ne=0;
 I visits=0,aug=0,flips=0,solves=0,unchanged=0,skip=0;
 Engine(const Trace& g):g(g),n(g.n),m(g.m),adj(n),cap(n),load(n),f(m),mark(n),visit(n),prev(n),dist(n),it(n),ip(m),jp(m),chosen(n),active(m){}
 inline int other(int e,int v)const{return g.edges[e].l^g.edges[e].r^v;}
 inline void select(int v,bool b){
    if(chosen[v]!=b){cost+=b?cap[v]:-cap[v];chosen[v]=b;}
 }
 inline void add(int e,int x){
    auto a=g.edges[e];load[a.l]+=x;load[a.r]+=x;f[e]+=x;flow+=x;
 }
 void touch(int v){if(mark[v]!=stamp){dirty.push_back(v);mark[v]=stamp;}}
 void erase(int v,int pos){
    auto &a=adj[v];int e=a.back();a[pos]=e;a.pop_back();
    (g.edges[e].l==v?ip:jp)[e]=pos;
 }
 void change(const Batch& u){
    ++stamp;dirty.clear();
    for(int e:u.off){
        auto a=g.edges[e];touch(a.l);touch(a.r);
        add(e,-f[e]);erase(a.l,ip[e]);erase(a.r,jp[e]);active[e]=0;--ne;
    }
    for(auto x:u.price){
        int v=x.first;touch(v);
        if(chosen[v])cost+=x.second-cap[v];
        cap[v]=x.second;
        if(load[v]>cap[v])for(int e:adj[v])if(f[e]){
            touch(other(e,v));add(e,-min(f[e],load[v]-cap[v]));
            if(load[v]==cap[v])break;
        }
    }
    for(int e:u.on){
        auto a=g.edges[e];touch(a.l);touch(a.r);
        active[e]=1;ip[e]=adj[a.l].size();jp[e]=adj[a.r].size();
        adj[a.l].push_back(e);adj[a.r].push_back(e);++ne;
    }
    for(int v:dirty)if(adj[v].empty())select(v,false);
 }
 // Residual flow with implicit source and sink. Split affected components only.
 int send(int v,int a){
    bool right=v>=n/2;
    if(right && cap[v]>load[v])return min(a,cap[v]-load[v]);
    for(int &k=it[v];k<(int)adj[v].size();++k){
        int e=adj[v][k],w=other(e,v);
        if(dist[w]!=dist[v]+1 || (right&&!f[e]))continue;
        int d=send(w,right?min(a,f[e]):a);
        if(d){add(e,right?-d:d);return d;}
    }
    return 0;
 }
 void exact(bool cold){
    ++solves; comp.clear();++seq;
    if(cold){
        for(int v=0;v<n;v++)if(!adj[v].empty()){
            comp.push_back(v);
            if(v<n/2)for(int e:adj[v])if(f[e])add(e,-f[e]);
        }
    }else{
        for(int v:dirty)if(!adj[v].empty()){visit[v]=seq;comp.push_back(v);}
        for(size_t k=0;k<comp.size();k++){
            int v=comp[k];
            for(int e:adj[v]){int w=other(e,v);if(visit[w]!=seq){visit[w]=seq;comp.push_back(w);}}
        }
    }
    visits+=comp.size();
    for(int v:comp)if(v<n/2&&load[v]<cap[v])for(int e:adj[v]){
        int w=g.edges[e].r;
        int d=min(cap[v]-load[v],cap[w]-load[w]);
        if(d)add(e,d);
        if(cap[v]==load[v])break;
    }
    while(true){
        que.clear();bool found=false;
        for(int v:comp){
            it[v]=0;dist[v]=-1;
            if(v<n/2&&cap[v]>load[v]){dist[v]=0;que.push_back(v);}
        }
        for(size_t i=0;i<que.size();i++){
            int v=que[i];
            if(v>=n/2&&load[v]<cap[v]){found=true;continue;}
            for(int e:adj[v])if(v<n/2||f[e]){
                int w=other(e,v);
                if(dist[w]==-1){dist[w]=dist[v]+1;que.push_back(w);}
            }
        }
        if(!found)break;
        for(int v:comp)if(!dist[v]){
            while(load[v]<cap[v]&&send(v,cap[v]-load[v]))++aug;
        }
    }
    for(int v:comp)select(v,(v<n/2)==(dist[v]==-1));
 }
 // Repair an unsaturated selected vertex. Traverse only uncovered-side
 // neighbours and their positive dual edges, in either orientation.
 void tighten(int start){
    while(chosen[start]&&load[start]<cap[start]){
        ++seq;que.clear();que.push_back(start);visit[start]=seq;int end=-1;
        for(size_t k=0;k<que.size()&&end<0;++k){
            int v=que[k];++visits;
            for(int e:adj[v]){
                int w=other(e,v);
                if(visit[w]==seq||chosen[w]||chosen[v]==0)continue;
                visit[w]=seq;prev[w]=e;que.push_back(w);
                if(load[w]<cap[w]){end=w;break;}
                for(int j:adj[w])if(f[j]){
                    int u=other(j,w);
                    if(visit[u]!=seq){prev[u]=j;visit[u]=seq;que.push_back(u);}
                }
            }
        }
        if(end<0){
            for(int v:que)select(v,!chosen[v]);
            ++flips;return;
        }
        int d=min(cap[start]-load[start],cap[end]-load[end]);
        for(int v=end;v!=start;){
            int e=prev[v];if(chosen[v])d=min(d,f[e]);v=other(e,v);
        }
        for(int v=end;v!=start;){
            int e=prev[v];add(e,chosen[v]?-d:d);v=other(e,v);
        }
        ++aug;
    }
 }
 void repair(const Batch& u){
    for(int e:u.on){
        int v=g.edges[e].l,w=g.edges[e].r;
        if(chosen[v]||chosen[w])continue;
        if(load[w]<load[v]||(load[w]==load[v]&&cap[w]<cap[v]))swap(v,w);
        // A newly selected vertex must not share a positive dual edge with another selected vertex.
        if(load[v])for(int j:adj[v])if(f[j]){
            touch(other(j,v));add(j,-f[j]);
        }
        select(v,true);
    }
    for(int v:dirty)if(chosen[v]&&load[v]<cap[v])tighten(v);
 }
 void update(const Batch& u,int mode,bool initial){
    if(!initial&&u.off.empty()&&u.on.empty()&&u.price.empty()){++unchanged;return;}
    change(u);
    if(initial||mode==0){exact(true);return;}
    if(mode>=2&&cost==flow){
        bool ok=true;for(int e:u.on)if(!chosen[g.edges[e].l]&&!chosen[g.edges[e].r]){ok=false;break;}
        if(ok){++skip;return;}
    }
    if(mode==3 && 8*(u.on.size()+u.off.size())<=size_t(max(1,ne)))repair(u);
    else exact(false);
 }
 void check(){
    I a=0,b=0;
    for(int e=0;e<m;e++){
        auto x=g.edges[e];
        assert(f[e]>=0);
        if(active[e])assert(chosen[x.l]||chosen[x.r]);
        else assert(!f[e]);
        if(f[e])assert(chosen[x.l]!=chosen[x.r]);
        b+=f[e];
    }
    for(int v=0;v<n;v++){
        int l=0;for(int e:adj[v]){assert(active[e]);l+=f[e];}
        assert(l==load[v]&&l<=cap[v]);
        if(chosen[v]){a+=cap[v];assert(l==cap[v]);}
    }
    assert(a==cost&&b==flow&&a==b);
 }
};

volatile I sink=0;
int main(int argc,char** argv){
 assert(argc==3);
 ifstream in(argv[1]);assert(in);
 ofstream out(string(argv[2])+".csv"),costs(string(argv[2])+"_cost.csv");
 out<<"name,mode,rep,init_ns,refresh_ns,steps,identical,guard_skip,solves,visits,augments,flips\n";
 costs<<"name,step,cost,active,on,off,prices\n";
 string name;int n,m,s,r; mt19937 rng(75019);
 while(in>>name>>n>>m>>s>>r){
    Trace g{n,m};g.edges.resize(m);g.steps.resize(s);
    for(auto &e:g.edges){in>>e.l>>e.r;assert(0<=e.l&&e.l<n/2&&e.r>=n/2&&e.r<n);}
    for(auto &b:g.steps){
        int x,y,z;in>>x>>y>>z;b.off.resize(x);b.on.resize(y);b.price.resize(z);
        for(int &i:b.off)in>>i;for(int &i:b.on)in>>i;for(auto &p:b.price)in>>p.first>>p.second;
    }
    assert(in);vector<I> ref(s);
    for(int a=0;a<4;a++){
        Engine e(g);
        for(int t=0;t<s;t++){
            e.update(g.steps[t],a,t==0);e.check();
            if(!a){ref[t]=e.cost;auto &b=g.steps[t];
                costs<<name<<","<<t<<","<<e.cost<<","<<e.ne<<","<<b.on.size()<<","<<b.off.size()<<","<<b.price.size()<<"\n";}
            else assert(ref[t]==e.cost);
        }
    }
    LARGE_INTEGER freq;QueryPerformanceFrequency(&freq);assert(freq.QuadPart>=1000000);
    auto now=[](){ LARGE_INTEGER x;QueryPerformanceCounter(&x);return x.QuadPart; };
    int batch=s==49?64:(s==257?8:1);
    auto ns=[&](I ticks){return (I)(ticks*1.e9/freq.QuadPart/batch+0.5);};
    vector<int> ord{0,1,2,3};int rounds=r>3?12:3;
    for(int j=0;j<rounds;j++){
        if(j%4==0)shuffle(ord.begin(),ord.end(),rng);else rotate(ord.begin(),ord.begin()+1,ord.end());
        for(int a:ord){
            I init=0,refresh=0;for(int rep=0;rep<batch;rep++){
            auto b=now(); Engine e(g);e.update(g.steps[0],a,true);
            auto mid=now();
            for(int t=1;t<s;t++){e.update(g.steps[t],a,false);sink+=e.cost;assert(e.cost==ref[t]);}
            auto end=now(); init+=mid-b;refresh+=end-mid;if(rep!=batch-1)continue;
            out<<name<<","<<a<<","<<j<<","<<ns(init)<<","<<ns(refresh)<<","<<s-1<<","<<e.unchanged<<","<<e.skip<<","<<e.solves<<","<<e.visits<<","<<e.aug<<","<<e.flips<<"\n";}
        }
    }
    out.flush();costs.flush();
 }
 cerr<<"Finished "<<argv[1]<<" checksum "<<sink<<"\n";
}
