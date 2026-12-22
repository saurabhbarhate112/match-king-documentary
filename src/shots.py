"""shot registry"""
S={}
import shots_a,shots_b,shots_c,shots_d
for m in (shots_a,shots_b,shots_c,shots_d): S.update(m.SH)
