// Calcolo della LDA diagonale su permutazioni appaiate. 4 osservazioni per classe e famiglia.
// A e B sono già centrate con la media della famiglia sulle 8 osservazioni.
// La somma dei quadrati resta fissa, la media di classe va ristimata a ogni permutazione.
#include <vector>
#include <algorithm>
#include <cmath>
extern "C" void run(int n, int d, int r, int threads, const double* z, const double* dif,
                    const double* ex2, const double* sd, const double* signs, double* output){
    const double scale=1./(4*(n-1));
    #pragma omp parallel num_threads(threads)
    {
        std::vector<double> mu(d),tmp(d);
        #pragma omp for schedule(static)
        for(int i=0;i<r;i++){
            int wins=0;
            const double* tot=sd+1L*i*d;
            for(int f=0;f<n;f++){
                const double* s=signs+1L*i*n*4+4*f;
                const double* D=dif+4L*f*d;
                const double* sum=ex2+1L*f*d;
                double ave=0;
                #pragma omp simd reduction(+:ave)
                for(int j=0;j<d;j++){
                    double delta=(tot[j]-s[0]*D[j]-s[1]*D[j+d]-s[2]*D[j+2*d]-s[3]*D[j+3*d])*scale;
                    mu[j]=delta;
                    double v=sum[j]-.25*delta*delta;
                    tmp[j]=v;
                    ave+=v;
                }
                double ridge=.01*ave/d;
                const double* x=z+8L*f*d;
                double a=0,b=0,c=0,e=0,g=0,h=0,k=0,l=0;
                #pragma omp simd reduction(+:a,b,c,e,g,h,k,l)
                for(int j=0;j<d;j++){
                    double w=mu[j]/std::max(tmp[j]+ridge,1e-18);
                    a+=x[j]*w; b+=x[j+d]*w; c+=x[j+2*d]*w; e+=x[j+3*d]*w;
                    g+=x[j+4*d]*w; h+=x[j+5*d]*w; k+=x[j+6*d]*w; l+=x[j+7*d]*w;
                }
                double u[]={a,b,c,e};double v[]={g,h,k,l};
                for(int j=0;j<4;j++) if(s[j]<0)std::swap(u[j],v[j]);
                for(int j=0;j<4;j++)for(int t=0;t<4;t++)wins+=int(u[j]>v[t])*2+int(u[j]==v[t]);
            }
            output[i]=wins/(32.*n);
        }
    }
}
