static void setup(int f);static void post(int f);
int main(int c,char**a){for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  static int L[4000];int n=0;if(c>3){char*s=strtok(a[3],",");while(s){L[n++]=atoi(s);s=strtok(0,",");}}else for(n=0;n<NO;n++)L[n]=n;
  size_t fb=W*H*3,gb=W*H;u8*B=mmap(0,n*(fb+gb),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);volatile int*ix=mmap(0,4096,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);
  int J=sysconf(_SC_NPROCESSORS_ONLN);for(int j=0;j<J;j++)if(!fork()){int i;while((i=__sync_fetch_and_add(ix,1))<n){setup(L[i]);draw();post(L[i]);memcpy(B+i*fb,out,fb);memcpy(B+n*fb+i*gb,gl,gb);}_exit(0);}while(wait(0)>0);
  FILE*o=fopen(a[1],"wb");fwrite(B,1,n*fb,o);fclose(o);if(c>2){o=fopen(a[2],"wb");fwrite(B+n*fb,1,n*gb,o);fclose(o);}return 0;}
