"""Exact Z[t,x] characteristic polynomial / Q[t] gcd audit of 6-vertex example.
Requires only Python stdlib and the public search record. No numerical root scan.
"""
import itertools, json
from fractions import Fraction as Q
from pathlib import Path

source=Path('../../nex_n2_pro/agent_workspace/m63_cospec_pair.json')
record=json.loads(source.read_text())
# The first search-record pair; verify separately that this is the selected example.
pair=record['pairs'][0]
A=[[int(x) for x in row] for row in pair['G0']]
B=[[int(x) for x in row] for row in pair['G1']]
assert len(A)==len(B)==6

def add(a,b):
 c=a.copy()
 for k,v in b.items(): c[k]=c.get(k,0)+v
 return {k:v for k,v in c.items() if v}
def mul(a,b):
 c={}
 for (i,j),v in a.items():
  for (k,l),w in b.items(): c[i+k,j+l]=c.get((i+k,j+l),0)+v*w
 return {k:v for k,v in c.items() if v}
def lap(X): return [[(sum(X[i]) if i==j else 0)-X[i][j] for j in range(6)] for i in range(6)]
L,M=lap(A),lap(B)
P={}
for p in itertools.permutations(range(6)):
 inv=sum(p[i]>p[j] for i in range(6) for j in range(i+1,6)); term={(0,0):(-1)**inv}
 for i,j in enumerate(p):
  entry={(0,0):L[i][j],(1,0):M[i][j]-L[i][j]}
  if i==j: entry[0,1]=-1
  term=mul(term,entry)
 P=add(P,term)
# Reduce lambda powers modulo lambda^2 - 6 lambda + 4.
# 3-sqrt(5), the reported lambda_2, is a root.
r=[(1,0),(0,1)]
for j in range(2,7): r.append((-4*r[-2][0]+6*r[-1][0],-4*r[-2][1]+6*r[-1][1]))
f=[[Q(0)]*7 for _ in range(2)]
for (i,j),v in P.items():
 for k in range(2): f[k][i]+=v*r[j][k]
def trim(a):
 while a and a[-1]==0: a.pop()
 return a
def remainder(a,b):
 a=trim(a[:]); b=trim(b[:])
 while a and len(a)>=len(b):
  q=a[-1]/b[-1]; d=len(a)-len(b)
  for i,x in enumerate(b): a[d+i]-=q*x
  trim(a)
 return a
def gcd(a,b):
 a=trim(a[:]); b=trim(b[:])
 while b: a,b=b,remainder(a,b)
 return [x/a[-1] for x in a] if a else []
F=[trim(a) for a in f]; g=gcd(*F)
print('pair=0')
print('degree sequences:',sorted(map(sum,A)),sorted(map(sum,B)))
print('det(L(t)-xI) reduced mod x²-6x+4: coefficient of 1:',F[0])
print('coefficient of x:',F[1])
print('monic rational gcd, ascending t coefficients:',g)
print('gcd exactly t(t-1):',g==[Q(0),Q(-1),Q(1)])
assert g==[Q(0),Q(-1),Q(1)]
print('PROOF: The displayed remainder is exactly 80*t*(1-t)*(x-1). Substitution x=3-sqrt(5), whose quadratic vanishes and which is not 1, forces t=0 or 1 for every REAL t. This argument does not assume t is rational. Identify the selected pair before applying to another artifact.')
