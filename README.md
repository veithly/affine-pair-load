# Affine Pair Load

For two finite sets of integer marks, certify this guarantee for **every**
red/blue coloring: either the red points of the first set have a repeated
positive difference, or the blue points of the second set have a repeated
sum of distinct ordered-by-size endpoints. The repetition quota is a
positive integer. The check uses only common marks, in their tightest
integer affine frame; a failed certificate is inconclusive.

    >>> from affine_pair_load import certify, verify, hit_for_coloring
    >>> c = certify(range(20), range(1, 22), 2)
    >>> verify(range(20), range(1, 22), c)
    True
    >>> hit = hit_for_coloring(c, {1, 2, 3, 4, 5, 6, 7})
    >>> hit.kind, hit.label, len(hit.pairs)
    ('difference', 1, 2)

If the common marks have compressed width `m`, there are at most `m-1`
possible positive differences and at most `max(0,2*m-3)` possible sums of
distinct marks. A color class whose unordered pairs exceed the relevant
bin count times `quota-1` supplies a witness. The certificate records
two such size thresholds, whose sum minus one may not exceed the number
of common marks. Exact integer arithmetic is used throughout. The search
routine returns actual endpoint pairs for a supplied coloring; it does
not enumerate all colorings.
