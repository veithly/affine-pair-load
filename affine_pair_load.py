"""Independent certificates for sum/difference loads under a two-color partition."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import gcd, isqrt


@dataclass(frozen=True)
class Certificate:
    marks: tuple[int, ...]
    stride: int
    columns: int
    quota: int
    red_needed: int
    blue_needed: int


@dataclass(frozen=True)
class Hit:
    kind: str
    label: int
    pairs: tuple[tuple[int, int], ...]


def _over(budget):
    return (1 + isqrt(1 + 8*budget)) // 2 + 1


def _frame(left, right):
    marks = tuple(sorted(set(left) & set(right)))
    step = 0
    if marks:
        step = gcd(*(x-marks[0] for x in marks))
    step = max(1,step)
    columns = (marks[-1]-marks[0])//step+1 if marks else 0
    return marks, step, columns


def certify(left, right, quota):
    """Return a sufficient certificate, or None when this test is inconclusive."""
    if quota < 1:
        raise ValueError("quota must be positive")
    marks, stride, length = _frame(left,right)
    red = _over(max(0,length-1)*(quota-1))
    blue = _over(max(0,2*length-3)*(quota-1))
    if len(marks) < red+blue-1:
        return None
    return Certificate(marks,stride,length,quota,red,blue)


def verify(left, right, certificate):
    """Check a certificate without searching colorings or pair labels."""
    if not isinstance(certificate, Certificate):
        return False
    marks, stride, length = _frame(left,right)
    c = certificate
    if (c.marks,c.stride,c.columns) != (marks,stride,length):
        return False
    if c.quota < 1 or min(c.red_needed,c.blue_needed) < 2:
        return False
    rb = max(0,length-1)*(c.quota-1)
    bb = max(0,2*length-3)*(c.quota-1)
    return (c.red_needed*(c.red_needed-1)//2 > rb
            and c.blue_needed*(c.blue_needed-1)//2 > bb
            and len(marks) >= c.red_needed+c.blue_needed-1)


def hit_for_coloring(certificate, red_points):
    """Retrieve a quota-sized repeated label on the certified common marks."""
    if not isinstance(certificate, Certificate):
        raise TypeError("certificate is required")
    if not verify(certificate.marks,certificate.marks,certificate):
        raise ValueError("invalid certificate")
    colors = set(red_points)
    red = [x for x in certificate.marks if x in colors]
    blue = [x for x in certificate.marks if x not in colors]
    pairs = defaultdict(list)
    use_difference = len(red) >= certificate.red_needed
    for u,v in combinations(red if use_difference else blue,2):
        key = v-u if use_difference else u+v
        bucket = pairs[key]
        bucket.append((u,v))
        if len(bucket) == certificate.quota:
            return Hit("difference" if use_difference else "sum",key,tuple(bucket))
    raise AssertionError("a checked sufficient certificate must yield a witness")
