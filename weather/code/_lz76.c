
long lz76(const unsigned char*s,long n){long i=0,k=1,l=1,k_max=1,c=1;
 while(1){ if(s[i+k-1]==s[l+k-1]){k++; if(l+k>n){c++;break;}} else { if(k>k_max)k_max=k; i++; if(i==l){c++; l+=k_max; if(l+1>n)break; i=0;k=1;k_max=1;} else k=1; } } return c;}