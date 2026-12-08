# Join Domain — prospective native clustering audit

Frozen before authored-cohort scoring, December8,2026. Selected Prompt2Box final EMNLP2026 paper DOI10.18653/2026.emnlp-main.2495, all28pages/AppendicesA–J/equations1–26/Figures1–9/Tables1–10 read and rendered. Current official repository zawedcvg/Prompt2Box commit44c5185bdc27d161b683f9bdf0da383b9362c7f2, Apache2.0. Printed old repository404; newer link resolved from authors' project site. Full relevant clustering/vector/wrapper/util/similarity implementations and license read before design. No scientific cohort outcome or native execution inspected before this seal.

## Question and declared hypothesis

Does the released softened log-join-excess kernel supply finite, domain-supported priorities throughout clustering on a fixed authored box grid, and does changing dtype/input order affect the resulting multiscale weakness diagnostic? Hypothesis: domain checks and explicit hard-geometric fallback will expose unsupported soft-priority states rather than silently treating a finite clamped log as valid evidence. The source paper does not claim universal numerical validity or permutation invariance. This is an implementation/geometry stress audit, not a refutation of learned-prompt benchmarks.

The extension is a *domain gate with an explicit kernel switch*. At the first stage where any active candidate's primitive computation is unsupported, retain the earlier native merges, stop using native soft priorities and finish from that partition using exact hard Equation21 join excess, with stable member-ID ties. Unsupported means a nonfinite primitive/priority, log-intersection greater than either log-individual-volume, a nonpositive union subtraction (log intersection >= log sum of individual volumes), or a nonpositive final subtraction (log union >= log join). Equal final logs are marked unresolved at working precision, not proof of a negative mathematical gap. A finite source clamp does not override this check. This conservative gate may switch because of an unselected candidate. Kernel switching changes semantics; it is not a repaired soft model, a guarantee of better clustering, or a claimed novel geometric inequality.

## Frozen cohort and information

Exactly five authored 2D axis-aligned positive-width boxes per context. Stable IDs A–E retain scores0,1,2,3,4 respectively, regardless of input order. Scores are authored mathematical labels, not LLM evaluations. All geometry/source methods see identical boxes and scores are used only after clustering, never to choose merges.

Six templates, ordered as listed, corners (lower;upper):
1. nested: squares centered at(0,0), halfwidths1,2,3,4,5.
2. separated: unit squares with lower corners(0,0),(3,0),(0,3),(3,3),(7,1).
3. touching: unit squares with lower corners(0,0),(1,0),(0,1),(1,1),(3,0).
4. overlap-chain: rectangles lower(i,0),upper(i+2,2), i=0..4.
5. crossing: (0,0;8,1),(0,0;1,8),(3,0;4,8),(0,3;8,4),(2,2;6,6).
6. duplicate: (0,0;2,2),(0,0;2,2),(0,0;4,4),(1,1;3,3),(5,0;7,2).

Cross each with coordinate scale1/16,1,16 and four input orders ABCDE,BCDEA,EDCBA,ACEBD, nested in that order:72 contexts. Exact rational authored corners frozen before scoring. Native dtypefloat32/float64 yields144 native runs. Scale changes are kernel stressors; fixed soft temperatures mean they change the softened geometry, so scale effects are not labeled purely floating-point errors. The exact hard control is invariant under positive common scaling; center Ward topology can have exact ties. No random sampling/seeds, tuning, exclusions, held-out natural dataset or optional stopping. Every context retained, including exceptions. Four merge stages,20 active candidate states per complete five-item run, with primitive quantities retained; denominators state both contexts and candidate records.

## Baselines, native execution and controls

Run unchanged source Cluster/HierarchicalClustering definitions and their unchanged BoxTensor/CenterDeltaBoxTensor, log1mexp and two batched geometry functions. A local AST loader selects those reviewed definitions without importing dataset/model/UI entry points. No body is edited. Vendor full source files plus source hash manifest and Apache license; the loader/dependency isolation is explicit. A subclass may observe queue snapshots and primitive candidate values but must call the unchanged parent algorithm and not alter queues, arithmetic, priorities or merges.

Construct CenterDeltaBoxTensor from authored lower/upper tensors using source from_zZ; record actual stored raw center/delta and derived corners, since conversion/softplus can round. Set CPU, one thread, eval/no-grad. Do not use MPS/CUDA, train/encode prompts, access participant/user records, load unsafe pickle, invoke external inference, W&B, remote datasets or the source's empty checkpoint path. Fixed source temperatures volume1/intersection.001. Python3.12, torch2.5.1,numpy2.2.1,scipy1.14.1,tqdm4.67.1; all actual installed versions locked. No claim that these dependencies reproduce the source's full training environment.

Retain source heap priorities, log individual/intersection/join/sum/union values and stage partitions. NaN/Inf are encoded as labeled strings in valid JSON, never changed to zero or dropped. Source exceptions become explicit failed-native records; continue to the next planned run. If a complete source tree exists despite unsupported candidates, display it as an observed native result with a warning. Heap ordering with NaN is not claimed to be a valid minimization rule.

Strong simple controls on the same authored corners:
- Exact hard Equation21: product of rational widths, exact intersection/set union, hard bounding-box join, minimum nonnegative excess; ties use sorted stable member tuples, independent of input position. This is a different kernel from native soft geometry, not a numerical replacement claimed identical to it.
- Source vector Cluster/VectorHierarchicalClustering definitions, unchanged via AST selection, SciPy Ward Euclidean on authored box centers in float64. The source calls Ward despite stale single-linkage comments. These are box centers, not learned vector encodings; this control does not reproduce the published vector baseline.
- Domain-gated fallback starts from the native prefix as defined above, then exact hard joins. A switched run is clearly labeled; if the native run throws before a retained prefix, begin with the original partition and preserve the exception.

## Endpoints and interpretation

Primary: count/denominator of144 native runs with any unsupported candidate stage, and count where the actual selected merge is unsupported. Separate nonfinite arithmetic, primitive domain inequality, equal-log unresolved subtraction, native exception and complete-tree status. Report candidate records/stages separately rather than treating dependent states as independent observations. Compare canonical stable-ID internal cluster sets between float32 andfloat64 for each of72 contexts; compare all four input orders within each of18 template-scale groups, separately for each dtype. Structural variation is not necessarily worse clustering.

Extension: switch count, first switch stage and cause; number of fallback hard merges and whether all exact hard priorities are nonnegative. Compare extension/native/hard/Ward trees and diagnostic counts without claiming improved semantic quality. The exact hard comparator's stable-ID tie rule should give identical canonical trees across all order/scale variants per template. A failure of that control must be retained, investigated and reported rather than silently changing inputs.

Secondary source-aligned weakness metrics on each complete tree: for each internal node w with at least2 leaves, S(w)=mean authored scores, cutoff R=1 (the exactly known25th percentile of0,1,2,3,4). Count qualifying internal nodes with S(w)<=1 at each minimum size ts=2..5; all-size count is ts2, discrete AUC sums these four counts, equivalently sum(|w|−1) over qualifying nodes. Root is included if it qualifies. Nested clusters share leaves and the measure is not a disjoint weakness count. Missing native trees have null metrics, not zero. No raw response quality, human specificity judgment, natural frequency, significance test, CI, timing superiority, learned-model or admission claim.

## Independent validation, controls and budget

Independent checker imports neither scorer nor native classes. Reconstruct rational hard corners, every hard candidate/intersection/join/union, all hard rounding-free minima and all exact score/weakness counts. Validate source queue membership/partitions/selected merges against retained native trace, flag unsupported arithmetic instead of declaring NaN comparisons passing. For finite supported native primitives, independently compute softened log volumes from stored actual corners using Python math stable logaddexp/softplus and compare with dtype-specific tolerances1e-4(float32),1e-9(float64) for primitive logs and1e-3/1e-7 for final cancellation-sensitive finite log gaps. Retain comparisons outside tolerance as findings, not amend the tolerances. Near-domain cancellation can amplify error; no rigorous interval certificate is claimed. Independently verify source Ward merge minima using exact rational within-cluster SSE on authored centers, allowing all exact tied minima. SciPy numerical tie deviations, if any, remain explicit findings.

At least7 analytic development controls (hard containment/zero excess, separated boxes, overlap inclusion-exclusion, negative-width rejection, stable-ID ties, null source metrics, multiscale weakness identity),10 invalid inputs and8 planted corruptions refreshed beyond file hashes. Preserve first failures. Two clean temporary local runs reproduce every exact authored/hard/summary scientific value; native float comparisons use exact tree/flag equality and numeric tolerances as above. A fresh Linux run is separate, with all scientific exact fields/tree/flags and dtype tolerances compared, not a blanket byte-identical native floating claim. Keep raw first run unchanged.

CPU only; study/check/controls and each rerun300second maximum. On timeout retain partial outputs and record scope; no cohort reduction/tuning. No internet during scoring. Any protocol amendment is written before new evaluation and labeled separate from the original.

## Application and publication

Join Domain will expose a saved five-box case, active candidate domains, observed native and control trees, the first explicit fallback transition, and exact weakness-count contributions. A visitor can compare dtype/order, step through saved merges, inspect numeric reasons and export the full case/candidate rows with source/input hashes. This is saved-result replay and separately labeled browser display arithmetic, not model inference or a paper-author site. Include text/table alternatives, phone layout, keyboard focus, pause/finite playback, invalid/empty/error/recovery states.

Publish only reviewed authored artifacts and appropriately attributed Apache source derivatives. Acquired PDF/figures, P2B saved prompts and private contact/machine metadata stay private. Current-student IESL form is not evidence of Harsh's enrollment or an open prospective-MS route. Facts-only outreach hold; no email, Gmail draft, form, issue or PR contact authorized/sent. Faculty-wide work remains incomplete until every eligible assigned site is independently verified.
