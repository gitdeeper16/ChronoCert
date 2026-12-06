import sys; sys.path.insert(0, "/home/claude/cc")
import cc_base as B
from cc_base import *
import cc_refs
import cc_c1 as c1, cc_c2 as c2, cc_c3 as c3
ORDER = ["1. Introduction", "2. Background", "3. Threat Model", "4. Corrected Mosca Formulation", "5. Chain Bottleneck and Sector Risk Model", "6. Wire-Size Inflation and Transport Impact",
         "7. Architecture, Pipeline and Implementation", "8. Methodology and Illustrative Sensitivity Analysis", "9. Integration, Limitations and Conclusion", "References",
         "Appendix A — Reproducibility", "Appendix B — Reference Verification Status", "Appendix C — Reconciliation with the Supplied Planning Figures and Claims", "Appendix D — Figure Provenance", "Appendix E — Open Items for the Author"]
def content():
    B.story.clear()
    c1.cover(); c1.toc(ORDER); c1.intro(); c1.background(); c1.model(); c2.mosca(); c2.chainmodel(); c2.wire(); c3.impl(); c3.method(); c3.close()
    c3.references(); c3.appA(); c3.appB(); c3.appC(); c3.appD(); c3.appE()
for n in (1, 2, 3, 4):
    B.reset_pass(1 if n == 1 else 2); content(); d = make_doc(); d.build(B.story); print("pass", n, "pages", d.page, "refs", len(B.CN))
print("UNUSED", [k for k in B.REFS if k not in B.CN])
