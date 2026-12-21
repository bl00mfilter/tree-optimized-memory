#define _GNU_SOURCE
#include <sys/wait.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>
#include <stdio.h>
static double ms(void){
  struct timespec t;
  clock_gettime(CLOCK_MONOTONIC,&t);
  return t.tv_sec*1000.+t.tv_nsec/1e6;
}
static double cpu(struct timeval t){return 1000.*t.tv_sec+t.tv_usec/1000.;}
int main(int argc,char **argv){
  struct rusage r;
  int status;
  double start=ms();
  pid_t p=fork();
  if(p<0)return 2;
  if(!p){
    if(!freopen("/dev/null","w",stdout))_exit(126);
    execv(argv[1],argv+1);
    _exit(127);
  }
  if(wait4(p,&status,0,&r)!=p || status)return 1;
  printf("%ld,%.6f,%.3f,%.3f,%ld,%ld\n",r.ru_maxrss,ms()-start,cpu(r.ru_utime),cpu(r.ru_stime),r.ru_minflt,r.ru_majflt);
}
