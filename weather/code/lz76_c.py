"""C implementation of the SAME Kaspar-Schuster LZ76 loop as ecosystem/ling.py:lz76 (identical control flow), used only for speed. Monkeypatches ling.lz76."""
import ctypes, os, subprocess, tempfile
SRC = r'''
long lz76(const unsigned char*s,long n){long i=0,k=1,l=1,k_max=1,c=1;
 while(1){ if(s[i+k-1]==s[l+k-1]){k++; if(l+k>n){c++;break;}} else { if(k>k_max)k_max=k; i++; if(i==l){c++; l+=k_max; if(l+1>n)break; i=0;k=1;k_max=1;} else k=1; } } return c;}'''
d = os.path.dirname(os.path.abspath(__file__)); so = d + "/_lz76.so"
if not os.path.exists(so):
    with open(d + "/_lz76.c", "w") as f: f.write(SRC)
    subprocess.check_call(["gcc", "-O2", "-shared", "-fPIC", "-o", so, d + "/_lz76.c"])
_L = ctypes.CDLL(so); _L.lz76.restype = ctypes.c_long; _L.lz76.argtypes = [ctypes.c_char_p, ctypes.c_long]
def lz76(s):
    b = s.encode() if isinstance(s, str) else bytes(s); return int(_L.lz76(b, len(b)))
def patch():
    import ling; ling.lz76 = lz76
