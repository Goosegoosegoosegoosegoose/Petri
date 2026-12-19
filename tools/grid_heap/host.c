/* the grid's Lua in a fixed heap: best fit, 8-byte headers, joins free blocks (like newlib's malloc) */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
static unsigned char *A; static size_t H; static int fails, quiet; static size_t used, top, hi;
typedef struct { uint32_t size, prev; } B;   /* size|1 = used; prev = size of the block before */
#define NX(b) ((B*)((char*)(b)+((b)->size&~1u)))
static B *end_(void){return (B*)(A+H-8);}
static void init(size_t h){H=h;A=aligned_alloc(16,h);B*b=(B*)A;b->size=(h-8)&~7u;b->prev=0;B*e=NX(b);e->size=1;e->prev=b->size;H=(char*)e-(char*)A+8;}
static void *al(size_t n){n=(n+8+7)&~7u;if(n<16)n=16;B*best=0;for(B*b=(B*)A;b!=end_();b=NX(b))if(!(b->size&1)&&b->size>=n&&(!best||b->size<best->size))best=b;
 if(!best)return 0;if(best->size-n>=16){uint32_t r=best->size-n;best->size=n;B*s=NX(best);s->size=r;s->prev=n;NX(s)->prev=r;}used+=best->size;if(used>top)top=used;best->size|=1;size_t p=(char*)NX(best)-(char*)A;if(p>hi)hi=p;return best+1;}
static void fr(void*p){if(!p)return;B*b=(B*)p-1;b->size&=~1u;used-=b->size;B*n=NX(b);if(n!=end_()&&!(n->size&1))b->size+=n->size;if(b->prev){B*q=(B*)((char*)b-b->prev);if(!(q->size&1)){q->size+=b->size;b=q;}}NX(b)->prev=b->size;}
static size_t largest(void){size_t m=0;for(B*b=(B*)A;b!=end_();b=NX(b))if(!(b->size&1)&&b->size>m)m=b->size;return m;}
static void*my(void*u,void*p,size_t o,size_t n){if(!n){fr(p);return 0;}
 if(!p){void*x=al(n);if(!x){fails++;if(!quiet)printf("  OUT OF MEMORY: wanted %zu, used %zu, largest free %zu\n",n,used,largest());}return x;}
 size_t have=(((B*)p-1)->size&~1u)-8;if(n<=have){B*b=(B*)p-1;size_t nn=(n+15)&~7u;if(nn<16)nn=16;if((b->size&~1u)-nn>=16){uint32_t r=(b->size&~1u)-nn;b->size=nn|1;B*s=NX(b);s->size=r|1;s->prev=nn;NX(s)->prev=r;fr(s+1);}return p;}
 B*b=(B*)p-1,*nx=NX(b);size_t nn=(n+15)&~7u;if(nx!=end_()&&!(nx->size&1)&&(b->size&~1u)+nx->size>=nn){uint32_t tot=(b->size&~1u)+nx->size;used+=nx->size;if(used>top)top=used;b->size=tot|1;NX(b)->prev=tot;return my(u,p,o,n);}
 void*x=al(n);if(!x){fails++;if(!quiet)printf("  OUT OF MEMORY: wanted %zu, used %zu, largest free %zu\n",n,used,largest());return 0;}memcpy(x,p,o);fr(p);return x;}
static int st(lua_State*L){lua_pushinteger(L,used);lua_pushinteger(L,top);lua_pushinteger(L,largest());lua_pushinteger(L,fails);top=used;return 4;}
static int rd(lua_State*L){const char*f=luaL_checkstring(L,1);char p[300];const char*ds[2]={getenv("STATE"),getenv("DIR")};for(int i=0;i<2;i++){if(!ds[i])continue;snprintf(p,300,"%s/%s",ds[i],f);FILE*h=fopen(p,"rb");if(h){fseek(h,0,2);long n=ftell(h);rewind(h);char*b=al(n+1);if(!b){printf("  read: no room for %ld, largest %zu\n",n,largest());fails++;fclose(h);return 0;}fread(b,1,n,h);fclose(h);lua_pushlstring(L,b,n);fr(b);return 1;}}return 0;}
static int wr(lua_State*L){size_t n;const char*f=luaL_checkstring(L,1),*s=luaL_checklstring(L,2,&n);char p[300];snprintf(p,300,"%s/%s",getenv("STATE"),f);FILE*h=fopen(p,"wb");fwrite(s,1,n,h);fclose(h);return 0;}
static int say(lua_State*L){printf("%s\n",luaL_checkstring(L,1));return 0;}
static int zero(lua_State*L){(void)L;return 0;}
static double T;static int tm(lua_State*L){lua_pushnumber(L,T);return 1;}static int tick(lua_State*L){T+=luaL_checknumber(L,1);return 0;}
static int rf(lua_State*L){lua_settop(L,1);rd(L);const char*s=lua_tostring(L,-1);if(s&&luaL_dostring(L,s))printf("ERR %s\n",lua_tostring(L,-1));return 0;}
int main(int c,char**v){init(atoi(v[1])*1024);lua_State*L=lua_newstate(my,0,luaL_makeseed(0));luaL_openlibs(L);
 const char*z[]={"grid_led","grid_led_rgb","grid_refresh","grid_intensity","midi_tx","metro_set","fs_remove_file","ps_raw",0};for(int i=0;z[i];i++)lua_register(L,z[i],zero);
 lua_register(L,"fs_read_file",rd);lua_register(L,"fs_write_file",wr);lua_register(L,"fs_run_file",rf);lua_register(L,"get_time",tm);lua_register(L,"TICK",tick);lua_register(L,"STAT",st);lua_register(L,"SAY",say);lua_register(L,"print",say);
 for(int i=2;i<c;i++){if(v[i][0]=='='){if(luaL_dostring(L,v[i]+1))printf("ERR %s\n",lua_tostring(L,-1));continue;}
  FILE*h=fopen(v[i],"rb");fseek(h,0,2);long n=ftell(h);rewind(h);char*b=al(n+1);fread(b,1,n,h);b[n]=0;fclose(h);int r=luaL_dostring(L,b);fr(b);if(r)printf("ERR %s\n",lua_tostring(L,-1));lua_gc(L,LUA_GCCOLLECT);printf("%s: used %zu top %zu largest free %zu fails %d\n",strrchr(v[i],'/'),used,top,largest(),fails);top=used;}
 return 0;}
