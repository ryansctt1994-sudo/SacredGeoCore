"""Regression tests for the experimental Albert algebra."""
import unittest
from fractions import Fraction as Q
from itertools import product

from research import albert as a
from smc.exceptional import cayley_dickson as cd
from smc.receipts import verify_receipt


def matrix(x):
    z = cd.zero(3)
    out = [[z for _ in range(3)] for _ in range(3)]
    for i in range(3):
        out[i][i] = cd.scale(cd.basis(3,0), x[i])
    for p,(i,j) in enumerate(a.PAIRS):
        out[i][j] = x[3+8*p:11+8*p]
        out[j][i] = cd.conj(out[i][j])
    return out


def reference(x,y):
    """Dense matrix product using recursive CD multiplication, not sparse table."""
    X,Y = matrix(x),matrix(y)
    out = [[cd.zero(3) for _ in range(3)] for _ in range(3)]
    for i,j,k in product(range(3),repeat=3):
        out[i][j] = cd.add(out[i][j],
            cd.scale(cd.add(cd.mul(X[i][k],Y[k][j]),cd.mul(Y[i][k],X[k][j])),Q(1,2)))
    return tuple(out[i][i][0] for i in range(3))+tuple(
        v for i,j in a.PAIRS for v in out[i][j])


class AlbertTests(unittest.TestCase):
    def test_coordinates(self):
        self.assertEqual(len(a.UNIT),27)
        for invalid in ([0]*26,[0]*26+[0.5],[0]*26+[True]):
            with self.assertRaises(ValueError):
                a.element(invalid)

    def test_reference(self):
        # Check every basis pair against the dense recursive implementation.
        # Avoid redundant symmetric pairs; both products are commutative.
        for i in range(27):
            for j in range(i,27):
                x,y = a.basis(i),a.basis(j)
                self.assertEqual(a.jordan(x,y),reference(x,y),(i,j))

    def test_diagonal_and_cubic(self):
        x = a.element((2,3,5)+(0,)*24)
        self.assertEqual(a.determinant(x),30)
        self.assertEqual(a.trace(x),10)
        self.assertEqual(a.jordan(x,a.adjoint(x)),a.scale(a.UNIT,30))
        # Oriented cyclic term with non-real units, compared to Newton trace formula.
        for s in (1,2,3,4):
            x = a.element(Q((i*s+3)%13-6,3) for i in range(27))
            x2 = a.jordan(x,x)
            t,t2,t3 = a.trace(x),a.trace(x2),a.trace(a.jordan(x,x2))
            self.assertEqual(a.determinant(x),(t**3-3*t*t2+2*t3)/6)
            self.assertEqual(a.jordan(x,a.adjoint(x)),a.scale(a.UNIT,a.determinant(x)))

    def test_projections(self):
        for u in [(0,)*8,(1,)*8,(0,Q(1,3),-2,0,0,1,0,0)]:
            p = a.projection(u)
            self.assertEqual(a.jordan(p,p),p)
            self.assertEqual(a.trace(p),1)
            self.assertEqual(a.adjoint(p),a.ZERO)

    def test_nonassociative(self):
        x,y = a.basis(0),a.basis(3)
        self.assertNotEqual(a.jordan(a.jordan(x,x),y),a.jordan(x,a.jordan(x,y)))

    def test_receipt(self):
        r = a.receipt()
        self.assertEqual(r["status"],"PASS",r["checks"])
        self.assertEqual(r["invariants"]["polarized_cases"],98658)
        self.assertEqual(r["invariants"]["derivation_dimension"],52)
        self.assertEqual(verify_receipt(r),[])
        self.assertEqual(r["governance"],{"authority":"O0","promotion":"HOLD","production":"UNESTABLISHED"})


if __name__ == "__main__":
    unittest.main()
