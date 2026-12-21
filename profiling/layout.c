#include "tree.h"
#include <stddef.h>
#include <malloc.h>
int main(void) {
  printf("sizeof(_info)=%zu align=%zu name=%zu mode=%zu size=%zu child=%zu\n",
     sizeof(struct _info),_Alignof(struct _info),offsetof(struct _info,name),
     offsetof(struct _info,mode),offsetof(struct _info,size),offsetof(struct _info,child));
#ifdef FULL
  printf("meta=%zu full=%zu\n",sizeof(struct file_meta),sizeof(struct full_info));
#endif
  size_t sizes[]={17,112,129,168};
  for(int i=0;i<4;i++){
    void *p=malloc(sizes[i]);
    printf("requested=%zu usable=%zu\n",sizes[i],malloc_usable_size(p));
    free(p);
  }
}
