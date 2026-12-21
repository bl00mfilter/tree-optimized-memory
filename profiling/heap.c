#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include <stdint.h>
/* Only linked calls from tree objects. Preserve alignment, omit header from totals. */
#include <string.h>
typedef struct header {
  struct header *prev,*next;
  size_t bytes;
  size_t seen;
  max_align_t align;
} header;
static header *head;
static void unlink_node(header *p){
  if(p->next)p->next->prev=p->prev;
  if(p->prev)p->prev->next=p->next;
  else head=p->next;
}
void *__real_malloc(size_t);
void *__real_calloc(size_t,size_t);
void *__real_realloc(void*,size_t);
void __real_free(void*);
static size_t live, peak, total, m,c,r,f;
static void *record(header *p,size_t old,size_t n){
  if(!p)return NULL;
  p->prev=NULL;p->next=head;p->seen=0;
  if(head)head->prev=p;
  head=p;
  p->bytes=n; live=live-old+n;total+=n;
  if(live>peak)peak=live;
  return p+1;
}
void *__wrap_malloc(size_t n){
  m++;return n>SIZE_MAX-sizeof(header)?NULL:record(__real_malloc(n+sizeof(header)),0,n);
}
void *__wrap_calloc(size_t a,size_t n){
  c++;if(a && n>(SIZE_MAX-sizeof(header))/a)return NULL;
  return record(__real_calloc(1,a*n+sizeof(header)),0,a*n);
}
void *__wrap_realloc(void *x,size_t n){
  header *p=x?(header*)x-1:NULL;
  size_t old=p?p->bytes:0;
  if(p)unlink_node(p);
  r++;return n>SIZE_MAX-sizeof(header)?NULL:record(__real_realloc(p,n+sizeof(header)),old,n);
}
void __wrap_free(void *x){
  f++;if(!x)return;
  header *p=(header*)x-1;unlink_node(p);live-=p->bytes;__real_free(p);
}
/* Conservative reachability of tree allocations from aligned global words.
   Track base pointers only. This diagnostic is not a general leak detector. */
extern char __data_start[],_end[];
static header **indexp;
static size_t count;
static int cmp(const void *a,const void *b){
  uintptr_t x=(uintptr_t)*(header*const*)a,y=(uintptr_t)*(header*const*)b;
  return (x>y)-(x<y);
}
static void mark(const void *base,size_t bytes){
  for(size_t i=0;i+sizeof(void*)<=bytes;i+=sizeof(void*)){
    uintptr_t v;
    memcpy(&v,(const char*)base+i,sizeof v);
    if(v<sizeof(header))continue;
    header *key=(header*)(v-sizeof(header));
    header **h=bsearch(&key,indexp,count,sizeof(header*),cmp);
    if(h && !(*h)->seen){
      (*h)->seen=1;
      mark(*h+1,(*h)->bytes);
    }
  }
}
__attribute__((destructor)) static void summary(void){
  size_t lost=0,bytes=0;
  for(header *p=head;p;p=p->next)count++;
  indexp=__real_malloc((count+1)*sizeof(header*));
  size_t i=0;
  for(header *p=head;p;p=p->next)indexp[i++]=p;
  qsort(indexp,count,sizeof(header*),cmp);
  mark(__data_start,(uintptr_t)_end-(uintptr_t)__data_start);
  for(header *p=head;p;p=p->next)if(!p->seen){lost++;bytes+=p->bytes;}
  fprintf(stderr,"%zu,%zu,%zu,%zu,%zu,%zu,%zu,%zu,%zu\n",peak,total,m,c,r,f,live,lost,bytes);
  __real_free(indexp);
}
