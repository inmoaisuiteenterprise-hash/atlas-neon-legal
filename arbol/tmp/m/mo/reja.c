// reja.c: mueve la cámara sobre una imagen con profundidad exacta por píxel. Cada píxel es un vértice; se dibujan los triángulos con z-buffer, así que lo cercano tapa de verdad a lo lejano. Lo que se destapa se rellena con el fondo.
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define Q(x,y) q[(y)*(long)w+(x)]
static inline int une(float p,float a,float b,float n,float e){ float s=fabsf(a-p),t=fabsf(n-b); float m=s>t?s:t, k=s<t?s:t; return fabsf(b-a)<=3*k+e||fabsf(b-a)<=1.3f*m*0+e; }
// corte: 1 si el vértice queda en el lado lejano de un borde (se quita, lleva color mezclado)
void bordes(const float*q,int w,int h,float e,int r,unsigned char*cx,unsigned char*cy,unsigned char*qu){
  memset(cx,0,(long)w*h); memset(cy,0,(long)w*h); memset(qu,0,(long)w*h);
  for(int y=0;y<h;y++) for(int x=1;x<w-2;x++) if(!une(Q(x-1,y),Q(x,y),Q(x+1,y),Q(x+2,y),e)){ cx[(long)y*w+x]=1; if(Q(x,y)<Q(x+1,y)){ for(int i=0;i<r&&x-i>=0;i++) if(Q(x-i,y)<Q(x+1,y)-e) qu[(long)y*w+x-i]=1; } else for(int i=1;i<=r&&x+i<w;i++) if(Q(x+i,y)<Q(x,y)-e) qu[(long)y*w+x+i]=1; }
  for(int y=1;y<h-2;y++) for(int x=0;x<w;x++) if(!une(Q(x,y-1),Q(x,y),Q(x,y+1),Q(x,y+2),e)){ cy[(long)y*w+x]=1; if(Q(x,y)<Q(x,y+1)){ for(int i=0;i<r&&y-i>=0;i++) if(Q(x,y-i)<Q(x,y+1)-e) qu[(long)(y-i)*w+x]=1; } else for(int i=1;i<=r&&y+i<h;i++) if(Q(x,y+i)<Q(x,y)-e) qu[(long)(y+i)*w+x]=1; }
}
static void tri(const float*a,const float*b,const float*c,float*U,float*V,float*D,int W,int H){
  float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(ar)<1e-6f) return; float iv=1/ar;
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int X0=(int)ceilf(x0-.001f),X1=(int)floorf(x1+.001f),Y0=(int)ceilf(y0-.001f),Y1=(int)floorf(y1+.001f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=W)X1=W-1; if(Y1>=H)Y1=H-1;
  for(int y=Y0;y<=Y1;y++) for(int x=X0;x<=X1;x++){ float s=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))*iv,t=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))*iv,r=1-s-t; if(s<-1e-4f||t<-1e-4f||r<-1e-4f) continue; float d=s*a[2]+t*b[2]+r*c[2]; long i=(long)y*W+x; if(d>D[i]){ D[i]=d; U[i]=s*a[3]+t*b[3]+r*c[3]; V[i]=s*a[4]+t*b[4]+r*c[4]; } }
}
// P=(cx,cy,k,pz,px,py,d0,cos,sin) en píxeles de salida (W,H); w0,mg: ancho y margen añadido a la imagen
void pinta(const float*q,int w,int h,int mg,const unsigned char*cx,const unsigned char*cy,const unsigned char*qu,const float*P,int W,int H,float*U,float*V,float*D,int nofill){
  long n=(long)W*H; for(long i=0;i<n;i++) D[i]=-1e9f;
  float *A=malloc(sizeof(float)*5*w),*B=malloc(sizeof(float)*5*w);
  for(int y=0;y<h;y++){ float*T=A;A=B;B=T;
    for(int x=0;x<w;x++){ float d=Q(x,y),u=x-mg+.5f,v=y-mg+.5f,e=P[2]*(1+P[3]*(d-P[6])),X=(u-P[0])*e+P[4]*(d-P[6]),Y=(v-P[1])*e+P[5]*(d-P[6]); B[5*x]=X*P[7]+Y*P[8]+W*.5f-.5f; B[5*x+1]=-X*P[8]+Y*P[7]+H*.5f-.5f; B[5*x+2]=d; B[5*x+3]=u-.5f; B[5*x+4]=v-.5f; }
    if(!y) continue; float mi=1e9f,ma=-1e9f; for(int x=0;x<w;x+=8){ float t=B[5*x+1]; if(t<mi)mi=t; if(t>ma)ma=t; t=A[5*x+1]; if(t<mi)mi=t; if(t>ma)ma=t; } if(ma<-60||mi>H+60) continue;
    long r0=(long)(y-1)*w,r1=(long)y*w;
    for(int x=0;x<w-1;x++){ if(B[5*x]<-60&&B[5*x+5]<-60) continue; if(B[5*x]>W+60&&B[5*x+5]>W+60) continue; int a=!qu[r0+x],b=!qu[r0+x+1],c=!qu[r1+x],d=!qu[r1+x+1]; if(cx[r0+x])a=b=a&&0; if(cx[r1+x])c=d=0; if(cy[r0+x])a=c=0; if(cy[r0+x+1])b=d=0;
      if(a&&b&&c) tri(A+5*x,A+5*x+5,B+5*x,U,V,D,W,H); else if(a&&b&&d) { tri(A+5*x,A+5*x+5,B+5*x+5,U,V,D,W,H); continue; } if(b&&c&&d) tri(A+5*x+5,B+5*x+5,B+5*x,U,V,D,W,H); else if(a&&c&&d) tri(A+5*x,B+5*x+5,B+5*x,U,V,D,W,H); } }
  free(A); free(B); if(nofill) return;
  // relleno: en 8 direcciones, el borde más lejano en profundidad; se copia el fondo en espejo
  static const int dx[8]={1,-1,0,0,1,-1,1,-1},dy[8]={0,0,1,-1,1,1,-1,-1}; float*D0=malloc(n*4); memcpy(D0,D,n*4);
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ long i=(long)y*W+x; if(D0[i]>-1e8f) continue; int mk=-1,mj=0,jj[8]; float dd[8],mx=-1e9f,mn=1e9f; for(int k=0;k<8;k++){ jj[k]=0; for(int j=1;j<200;j++){ int X=x+dx[k]*j,Y=y+dy[k]*j; if(X<0||Y<0||X>=W||Y>=H) break; float d=D0[(long)Y*W+X]; if(d>-1e8f){ jj[k]=j; dd[k]=d; if(d>mx)mx=d; if(d<mn)mn=d; break; } } }
    float me=1e9f; for(int k=0;k<8;k++) if(jj[k]&&(mx-mn<.004f||dd[k]<mx-.35f*(mx-mn))){ float c=jj[k]*(k>3?1.41f:1.f); if(c<me){ me=c; mk=k; mj=jj[k]; } } // lo destapado es fondo: el más cercano que no sea el objeto que tapaba
    if(mk<0){ U[i]=0; V[i]=0; D[i]=0; continue; } int X=x+dx[mk]*mj,Y=y+dy[mk]*mj; long e=(long)Y*W+X; int X2=X+dx[mk]*mj,Y2=Y+dy[mk]*mj; long f=(long)Y2*W+X2; if(X2>=0&&Y2>=0&&X2<W&&Y2<H&&D0[f]>-1e8f&&fabsf(D0[f]-D0[e])<.03f) e=f; U[i]=U[e]; V[i]=V[e]; D[i]=D0[e]; }
  free(D0);
}
// detalle del fondo destapado: en cada fila se copia en espejo el grano (alta frecuencia) del lado lejano
void grano(const unsigned char*hu,const float*D,const float*hf,int W,int H,float*im){
  #pragma omp parallel for
  for(int y=0;y<H;y++){ long r=(long)y*W; int x=0; while(x<W){ if(!hu[r+x]){x++;continue;} int a=x; while(x<W&&hu[r+x])x++; int b=x-1; float l=a>0?D[r+a-1]:9,q=b<W-1?D[r+b+1]:9; if(l>8&&q>8) continue; int iz=l<=q; if(fabsf(l-q)<.01f) iz=2; float ref=iz==1?l:iz==0?q:l;
      for(int i=a;i<=b;i++){ int s=iz==2?(i-a<b-i):iz; int m=s?2*a-1-i:2*b+1-i; if(m<0||m>=W||hu[r+m]||fabsf(D[r+m]-(iz==2?(s?l:q):ref))>.05f) continue; float w=1.f; for(int c=0;c<3;c++) im[3*(r+i)+c]+=w*hf[3*(r+m)+c]; } } }
}
