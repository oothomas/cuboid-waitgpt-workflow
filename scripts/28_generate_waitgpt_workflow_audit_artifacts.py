#!/usr/bin/env python3
"""Generate WaitGPT-style workflow audit artifacts for the cuboid project.

This script is intentionally declarative: it records the forensic workflow
inference used for the markdown report, CSV node/edge tables, Mermaid graph,
static SVG overview, and lightweight interactive HTML view. It does not read or
modify source data, legacy evidence, or analysis outputs.
"""

from __future__ import annotations

import csv
import html
import json
import textwrap
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = PROJECT_ROOT / "docs"
FIGURES_DIR = PROJECT_ROOT / "figures"


NODES = [
    {
        "node_id": "L01",
        "label": "Legacy project archive",
        "inferred_kind": "legacy_evidence_archive",
        "stage": "legacy_staging",
        "file_or_artifact_path": "../PROJECT_1/",
        "description": "Read-only legacy scripts, exported CSV/tree files, saved R objects, and manuscript evidence used to reconstruct the inherited workflow.",
        "evidence": "CUBOID_CH2_REDEVELOPMENT/AGENTS.md; outputs/reports/input_file_inventory_report.md; outputs/reports/surface_legacy_provenance_report.md",
        "confidence": "high",
        "notes": "Governance requires treating PROJECT_1 as read-only evidence.",
    },
    {
        "node_id": "I01",
        "label": "Legacy input inventory",
        "inferred_kind": "inventory_operation",
        "stage": "legacy_staging",
        "file_or_artifact_path": "scripts/01_inventory_legacy_inputs.R; outputs/tables/input_file_manifest.csv",
        "description": "Enumerated candidate legacy text, CSV, and tree inputs for redevelopment staging.",
        "evidence": "outputs/reports/input_file_inventory_report.md",
        "confidence": "high",
        "notes": "Report states 110 candidate files and 98 recommended copies.",
    },
    {
        "node_id": "I02",
        "label": "Copied/staged approved inputs",
        "inferred_kind": "data_staging_operation",
        "stage": "legacy_staging",
        "file_or_artifact_path": "scripts/03_copy_or_link_exported_primary_data.R; data/",
        "description": "Copied small approved legacy evidence into redevelopment data folders while preserving provenance.",
        "evidence": "outputs/reports/copied_input_report.md; data/README.md",
        "confidence": "high",
        "notes": "No links and no raw scans were staged.",
    },
    {
        "node_id": "V01",
        "label": "Input provenance and sample accounting",
        "inferred_kind": "verification_checkpoint",
        "stage": "legacy_staging",
        "file_or_artifact_path": "scripts/04_validate_specimen_metadata.R; outputs/reports/input_provenance_validation_report.md",
        "description": "Validated 423/76 legacy and 424/77 Neanderthal-inclusive branches and checked saved objects against staged files.",
        "evidence": "outputs/reports/input_provenance_validation_report.md",
        "confidence": "high",
        "notes": "Direct report evidence for 424 specimens, 77 taxa, and Neanderthal inclusion.",
    },
    {
        "node_id": "R01",
        "label": "Raw scans/meshes and landmarking source",
        "inferred_kind": "missing_or_external_source",
        "stage": "unresolved",
        "file_or_artifact_path": "not staged in CUBOID_CH2_REDEVELOPMENT",
        "description": "Laser surface scans and original landmarking environment are scientifically upstream but not present as active redevelopment inputs.",
        "evidence": "data/README.md; outputs/reports/input_file_inventory_report.md; manuscript methods records",
        "confidence": "low",
        "notes": "Checkpoint versus IDAV wording and exact software details remain author-confirmation items.",
    },
    {
        "node_id": "G01",
        "label": "424 landmark/specimen exports",
        "inferred_kind": "exported_primary_landmark_data",
        "stage": "morphometrics",
        "file_or_artifact_path": "data/analysis_ready/424_final_morphologika_species-labels.txt; data/analysis_ready/424_final_data.csv",
        "description": "Modern 424-specimen articular-facet landmark/metadata inputs used for GPA and ordination redevelopment.",
        "evidence": "outputs/reports/modern_424_gpa_pca_ppca_report.md",
        "confidence": "high",
        "notes": "Report describes 126 proximal/distal cuboid articular-facet landmarks/semilandmarks.",
    },
    {
        "node_id": "G02",
        "label": "Modern 424 GPA/PCA/pPCA",
        "inferred_kind": "geometric_morphometric_rebuild",
        "stage": "morphometrics",
        "file_or_artifact_path": "scripts/07c_modern_424_gpa_pca_ppca.R; data/processed/modern_424_gpagen_result.rds",
        "description": "Rebuilt generalized Procrustes analysis, ordinary PCA, and phylogenetic PCA trait sets for the 77-taxon branch.",
        "evidence": "outputs/reports/modern_424_gpa_pca_ppca_report.md",
        "confidence": "high",
        "notes": "Report gives validation correlations against legacy PC scores.",
    },
    {
        "node_id": "G03",
        "label": "Legacy 423/76 ordination branch",
        "inferred_kind": "legacy_ordination_branch",
        "stage": "morphometrics",
        "file_or_artifact_path": "scripts/07a_inventory_shape_ordination_inputs.R; data/exported_primary/",
        "description": "Legacy GPA/PCA/bgPCA evidence branch for reconstruction and comparison rather than the current primary branch.",
        "evidence": "outputs/reports/ordination_shape_input_inventory.md; outputs/reports/pca_ppca_rebuild_report.md",
        "confidence": "high",
        "notes": "Includes bgPCA/form_model_data423 as a separate legacy/visualization branch.",
    },
    {
        "node_id": "G04",
        "label": "Ordination trait sets",
        "inferred_kind": "analysis_ready_trait_tables",
        "stage": "morphometrics",
        "file_or_artifact_path": "data/analysis_ready/ordination_trait_sets/",
        "description": "Taxon mean shape, ordinary PCA, pPCA, and Procrustes-coordinate trait tables used by downstream comparative models.",
        "evidence": "outputs/reports/pca_ppca_rebuild_report.md; outputs/reports/modern_424_gpa_pca_ppca_report.md",
        "confidence": "high",
        "notes": "Contains legacy-exported, modern ordinary PCA, modern pPCA, and coordinate-derived branches.",
    },
    {
        "node_id": "T01",
        "label": "77-tip consensus phylogeny",
        "inferred_kind": "phylogenetic_tree_artifact",
        "stage": "asr_behavior",
        "file_or_artifact_path": "data/analysis_ready/branch_77_neanderthal/tree_77_consensus.nex",
        "description": "Current 77-terminal consensus tree including Homo_sapiens_neanderthalensis.",
        "evidence": "config/model_branches.yml; outputs/reports/phylo_size_corrected_model_input_preparation.md",
        "confidence": "high",
        "notes": "Used for pPCA, residualization, ASR branch preparation, OUwie, and SURFACE inputs.",
    },
    {
        "node_id": "A00",
        "label": "Allometry and size-QC screen",
        "inferred_kind": "size_shape_diagnostic",
        "stage": "morphometrics",
        "file_or_artifact_path": "scripts/13a_run_allometry_size_shape_models.R; outputs/reports/allometry_size_shape_dashboard.html; outputs/tables/allometry_*; outputs/figures/allometry_*",
        "description": "Tested size-shape association, screened size outliers, and provided diagnostics motivating residual shape analyses.",
        "evidence": "reports/15_primary_result_interpretation_and_manuscript_decisions.md; outputs/reports/allometry_size_shape_dashboard.html; outputs/reports/dashboard_shape_allometry.html",
        "confidence": "medium",
        "notes": "Used as a verification and interpretation checkpoint; exact all output filenames vary across reports.",
    },
    {
        "node_id": "G05",
        "label": "Phylogenetic size residualization",
        "inferred_kind": "trait_transformation_operation",
        "stage": "morphometrics",
        "file_or_artifact_path": "scripts/13b_prepare_phylogenetic_size_corrected_trait_sets.R",
        "description": "Regressed taxon mean Procrustes coordinates on mean_log_csize under Brownian phylogenetic GLS, then rebuilt residual PCA/pPCA axes.",
        "evidence": "outputs/reports/phylo_size_corrected_model_input_preparation.md; reports/15_primary_result_interpretation_and_manuscript_decisions.md",
        "confidence": "high",
        "notes": "Primary branch uses residual pPCA axes 1-4.",
    },
    {
        "node_id": "G06",
        "label": "Residual shape model inputs",
        "inferred_kind": "analysis_ready_model_inputs",
        "stage": "morphometrics",
        "file_or_artifact_path": "scripts/13c_prepare_size_corrected_model_inputs.R; data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/",
        "description": "OUwie and SURFACE-ready residual PCA/pPCA PC1-PC4 trait files and manifests.",
        "evidence": "outputs/reports/phylo_size_corrected_model_input_preparation.md",
        "confidence": "high",
        "notes": "Size is not modeled as a response in this shape-only branch.",
    },
    {
        "node_id": "B01",
        "label": "Behavior coding and evidence tiers",
        "inferred_kind": "behavior_coding_operation",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/09v_build_behavior_coding_matrix.py; data/behavior_coding/",
        "description": "Built tip-state coding matrix and publication evidence tiers for locomotor/environment states.",
        "evidence": "outputs/reports/asr_tip_state_coding_matrix_audit.md; outputs/reports/asr_tip_state_publication_evidence_framework.md",
        "confidence": "high",
        "notes": "Evidence tiers distinguish direct quantitative, genus-level, clade-level, and extinct-Homo support.",
    },
    {
        "node_id": "B02",
        "label": "Behavior state agreement audit",
        "inferred_kind": "verification_checkpoint",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/09x_audit_behavior_state_agreement.py; outputs/reports/asr_behavior_state_agreement_audit.md",
        "description": "Audited behavior-state agreement and flagged taxa with mixed or possible-conflict evidence.",
        "evidence": "outputs/reports/asr_behavior_state_agreement_audit.md",
        "confidence": "high",
        "notes": "Ateles_paniscus and Pygathrix_nemaeus flagged as possible conflicts in the report.",
    },
    {
        "node_id": "A01",
        "label": "BayesTraits root-conditioned ASR",
        "inferred_kind": "ancestral_state_reconstruction",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/09u_run_bayestraits_77_locomotor_root_conditioned_20M.py; outputs/tables/bayestraits_77_root_conditioned_*",
        "description": "Root-conditioned BayesTraits V4 ASR for environment and locomotor hypotheses on the 77-tip branch.",
        "evidence": "outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md",
        "confidence": "high",
        "notes": "Five chains, 20M iterations, 2M burn-in, sample 2000 for the reported locomotor run.",
    },
    {
        "node_id": "A02",
        "label": "ASR-to-OUwie regime branches",
        "inferred_kind": "regime_tree_construction",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/09s_construct_asr_v4_conditioned_regime_branches.py; data/analysis_ready/model_branches/ouwie_77_asr_v4_conditioned_current_5Menv_20Mloc_regime_branches/",
        "description": "Converted ASR posterior decisions into OUwie-ready regime trees and trait files for environment, collapsed locomotor, and split locomotor hypotheses.",
        "evidence": "outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md",
        "confidence": "high",
        "notes": "Includes max-posterior and threshold/inherit decision branches.",
    },
    {
        "node_id": "A03",
        "label": "Posterior-sampled ASR regime trees",
        "inferred_kind": "sensitivity_input_generation",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/09w_generate_asr_posterior_sampled_regime_trees.py; data/analysis_ready/model_branches/ouwie_77_asr_v4_conditioned_posterior_sampled_regime_branches/",
        "description": "Generated 100 approximate posterior-sampled collapsed-locomotor regime tree sets for sensitivity testing.",
        "evidence": "outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md",
        "confidence": "high",
        "notes": "Approximate marginal-node sampling; not full joint stochastic mapping.",
    },
    {
        "node_id": "A04",
        "label": "Deterministic legacy ASR graft",
        "inferred_kind": "legacy_regime_tree_derivation",
        "stage": "asr_behavior",
        "file_or_artifact_path": "scripts/08d_graft_neanderthal_asr_trees.R; data/analysis_ready/model_branches/asr_77_harmonized/",
        "description": "Inserted Neanderthal into legacy 76-tip node-labelled regime trees as a harmonization/provenance branch.",
        "evidence": "outputs/reports/asr77_neanderthal_graft_report.md",
        "confidence": "high",
        "notes": "Report says no ASR rerun; used as provenance/sensitivity context.",
    },
    {
        "node_id": "O01",
        "label": "OUwie full-form PC grid",
        "inferred_kind": "comparative_model_grid",
        "stage": "model_fitting",
        "file_or_artifact_path": "outputs/models/ouwie_joint_grid_pc1_pc4/; outputs/tables/ouwie_joint_grid_*",
        "description": "Matched BM1/BMS/OU1/OUM grid across legacy-exported, ordinary PCA, and pPCA trait branches and regime hypotheses.",
        "evidence": "outputs/reports/ouwie_joint_grid_summary_report.md",
        "confidence": "high",
        "notes": "Full-form branch includes log_csize with PC1-PC4.",
    },
    {
        "node_id": "O02",
        "label": "OUwie residual-shape grid",
        "inferred_kind": "comparative_model_grid_primary",
        "stage": "model_fitting",
        "file_or_artifact_path": "scripts/13d_build_ouwie_size_corrected_shape_grid.R; outputs/models/ouwie_size_corrected_shape_grid/; outputs/tables/ouwie_size_corrected_shape_grid_*",
        "description": "Primary matched model comparison for residual shape PC1-PC4; residual pPCA locomotor OUM is favored over BMS in the primary branch.",
        "evidence": "outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md; reports/15_primary_result_interpretation_and_manuscript_decisions.md",
        "confidence": "high",
        "notes": "Primary branch is residual pPCA, locomotor_collapsed6, max_posterior.",
    },
    {
        "node_id": "O03",
        "label": "OUwie identifiability audit",
        "inferred_kind": "model_parameter_diagnostic",
        "stage": "model_fitting",
        "file_or_artifact_path": "scripts/14b_build_ouwie_identifiability_dashboard.R; outputs/reports/ouwie_identifiability_audit.md",
        "description": "Audited saved OUwie model fits, parameter estimates, model selection, and identifiability diagnostics without rerunning the grid.",
        "evidence": "outputs/reports/ouwie_identifiability_audit.md",
        "confidence": "high",
        "notes": "Saved RDS fits are treated as authoritative inputs for this audit.",
    },
    {
        "node_id": "O04",
        "label": "Legacy saved OUwie results",
        "inferred_kind": "legacy_model_result_archive",
        "stage": "model_fitting",
        "file_or_artifact_path": "outputs/reports/saved_ouwie_results_report.md; PROJECT_1/",
        "description": "Legacy saved OUwie model evidence used for comparison and historical reconstruction, not the current primary branch.",
        "evidence": "outputs/reports/saved_ouwie_results_report.md; outputs/reports/saved_ouwie_table2_2_candidate_search_report.md",
        "confidence": "medium",
        "notes": "Exact historical software/package versions remain unresolved.",
    },
    {
        "node_id": "S01",
        "label": "Legacy SURFACE saved state",
        "inferred_kind": "legacy_surface_archive",
        "stage": "surface",
        "file_or_artifact_path": "../PROJECT_1/**/surface.save.Rdata; outputs/reports/surface_legacy_provenance_report.md",
        "description": "Saved legacy SURFACE workspace with 77-tip model data and threshold objects.",
        "evidence": "outputs/reports/surface_legacy_provenance_report.md",
        "confidence": "high",
        "notes": "Used as provenance/comparison; exact legacy SURFACE/ouch versions unresolved.",
    },
    {
        "node_id": "S02",
        "label": "SURFACE grid",
        "inferred_kind": "exploratory_adaptive_shift_grid",
        "stage": "surface",
        "file_or_artifact_path": "scripts/11d_run_surface_grid_job.R; scripts/11e_run_surface_grid_controller.py; outputs/models/surface_grid/",
        "description": "Exploratory SURFACE fits across six trait sets, including residual PCA and residual pPCA branches.",
        "evidence": "outputs/reports/surface_grid_summary.md",
        "confidence": "high",
        "notes": "Current manuscript governance treats SURFACE as exploratory context.",
    },
    {
        "node_id": "S03",
        "label": "SURFACE biological annotation",
        "inferred_kind": "exploratory_result_annotation",
        "stage": "surface",
        "file_or_artifact_path": "reports/17_surface_shift_manuscript_decision.md; outputs/tables/biological_surface_*",
        "description": "Annotated SURFACE shifts/regimes against locomotor and environment hypotheses for cautious manuscript context.",
        "evidence": "reports/17_surface_shift_manuscript_decision.md; outputs/reports/biological_interpretation_synthesis.md",
        "confidence": "high",
        "notes": "Agreement with locomotor regime labels is modest; not confirmatory evidence.",
    },
    {
        "node_id": "D01",
        "label": "Primary leverage sensitivity",
        "inferred_kind": "sensitivity_model_grid",
        "stage": "diagnostics",
        "file_or_artifact_path": "outputs/tables/primary_branch_leverage_sensitivity_*; outputs/reports/primary_branch_leverage_sensitivity_dashboard.html",
        "description": "Taxon-removal and bipedal-pooling sensitivity branches for the primary residual pPCA locomotor comparison.",
        "evidence": "outputs/reports/primary_branch_leverage_sensitivity_input_preparation.md; outputs/reports/primary_branch_leverage_sensitivity_dashboard.html",
        "confidence": "high",
        "notes": "Primary OUM support is not eliminated by tested removals or pooling.",
    },
    {
        "node_id": "D02",
        "label": "Primary ASR posterior sensitivity",
        "inferred_kind": "posterior_sensitivity_model_grid",
        "stage": "diagnostics",
        "file_or_artifact_path": "scripts/23b_summarize_primary_branch_asr_posterior_sensitivity.R; outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html",
        "description": "Compared OUM versus BMS across 100 posterior-sampled collapsed-locomotor ASR regime trees.",
        "evidence": "outputs/reports/primary_branch_asr_posterior_sensitivity_input_preparation.md; outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html",
        "confidence": "high",
        "notes": "OUM wins 100/100 in the bounded sensitivity dashboard.",
    },
    {
        "node_id": "D03",
        "label": "Targeted model adequacy simulations",
        "inferred_kind": "simulation_based_model_check",
        "stage": "diagnostics",
        "file_or_artifact_path": "scripts/21d_run_primary_branch_targeted_model_adequacy.R; outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html",
        "description": "Simulation-only adequacy check for baseline and pooled-regime OUM models.",
        "evidence": "outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html",
        "confidence": "high",
        "notes": "No refitting; core adequacy metrics pass while Homo-pair metrics remain cautionary.",
    },
    {
        "node_id": "D04",
        "label": "RRphylo rate diagnostics",
        "inferred_kind": "rate_heterogeneity_diagnostic",
        "stage": "diagnostics",
        "file_or_artifact_path": "outputs/reports/rrphylo_rate_robustness_dashboard.html",
        "description": "Exploratory branch-rate diagnostics highlighting Homo and Neanderthal high-rate leverage.",
        "evidence": "outputs/reports/rrphylo_rate_robustness_dashboard.html",
        "confidence": "high",
        "notes": "Exploratory because branch rates are not independent.",
    },
    {
        "node_id": "D05",
        "label": "Rate/diffusion robustness",
        "inferred_kind": "comparative_robustness_diagnostic",
        "stage": "diagnostics",
        "file_or_artifact_path": "outputs/reports/rate_diffusion_robustness_dashboard.html",
        "description": "Compared OUwie results with bounded diffusion and phylolm-style diagnostics.",
        "evidence": "outputs/reports/rate_diffusion_robustness_dashboard.html",
        "confidence": "high",
        "notes": "Dashboard explicitly says this does not replace OUwie matched comparisons.",
    },
    {
        "node_id": "P01",
        "label": "Primary result synthesis",
        "inferred_kind": "manuscript_decision_synthesis",
        "stage": "publication",
        "file_or_artifact_path": "reports/15_primary_result_interpretation_and_manuscript_decisions.md",
        "description": "Integrated primary OUwie support, sensitivities, rate caution, model adequacy, and SURFACE context into manuscript-safe claims.",
        "evidence": "reports/15_primary_result_interpretation_and_manuscript_decisions.md",
        "confidence": "high",
        "notes": "Author approval is still required for final manuscript claim changes.",
    },
    {
        "node_id": "P02",
        "label": "Publication figure/table build",
        "inferred_kind": "publication_artifact_rendering",
        "stage": "publication",
        "file_or_artifact_path": "scripts/26_build_manuscript_figures_tables_text.R; manuscript/figures/; manuscript/tables/",
        "description": "Rendered publication-facing figures, tables, and text snippets from curated outputs.",
        "evidence": "reports/19_publication_figure_table_visual_qa.md; manuscript/figures/; manuscript/tables/",
        "confidence": "high",
        "notes": "Multiple figure-number variants indicate iterative manuscript assembly.",
    },
    {
        "node_id": "P03",
        "label": "ASR tree figure rendering",
        "inferred_kind": "publication_figure_rendering",
        "stage": "publication",
        "file_or_artifact_path": "scripts/09u_render_maintext_asr_tree_figures.py; reports/23_main_text_tree_figure_redesign.md",
        "description": "Rendered dense 77-tip environment and locomotor tree figures for main text or supplement use.",
        "evidence": "reports/23_main_text_tree_figure_redesign.md; manuscript/figures/",
        "confidence": "high",
        "notes": "Report notes tree density and readability constraints.",
    },
    {
        "node_id": "P04",
        "label": "Quarto manuscript and supplement",
        "inferred_kind": "manuscript_rendering",
        "stage": "publication",
        "file_or_artifact_path": "scripts/18_render_manuscript.R; manuscript/main_text/chapter2_manuscript.qmd; manuscript/supplement/",
        "description": "Rendered manuscript and supplement artifacts from Quarto sources and publication figure/table outputs.",
        "evidence": "manuscript/main_text/chapter2_manuscript.qmd; manuscript/supplement/; scripts/18_render_manuscript.R",
        "confidence": "high",
        "notes": "AJBA is current target, with author approval required for substantive final incorporation.",
    },
    {
        "node_id": "P05",
        "label": "Dashboard and visual QA system",
        "inferred_kind": "reporting_and_quality_dashboard",
        "stage": "publication",
        "file_or_artifact_path": "scripts/27_update_dashboard_system.py; outputs/reports/dashboard_index.html; reports/19_publication_figure_table_visual_qa.md",
        "description": "Aggregated workstream dashboards and publication figure/table QA outputs.",
        "evidence": "outputs/reports/dashboard_index.html; reports/19_publication_figure_table_visual_qa.md; outputs/reports/20_dashboard_system_audit.md",
        "confidence": "high",
        "notes": "Dashboard source map is helpful but not a complete DAG registry.",
    },
    {
        "node_id": "U01",
        "label": "Dense correspondence / learned morphospace branch not found",
        "inferred_kind": "unresolved_absent_branch",
        "stage": "unresolved",
        "file_or_artifact_path": "not found in active redevelopment audit",
        "description": "No active scripts, mesh artifacts, checkpoints, or outputs were found for dense correspondence, functional maps, common-basis learning, or learned morphospace in CUBOID_CH2_REDEVELOPMENT.",
        "evidence": "recursive file-type inventory; keyword search for dense correspondence, functional maps, mesh formats, checkpoints",
        "confidence": "medium",
        "notes": "This is an absence finding for the audited active project tree, not proof that such work never existed elsewhere.",
    },
]


EDGES = [
    ("L01", "I01", "inventoried", "outputs/reports/input_file_inventory_report.md", "110 candidate files; 98 recommended copies", "high", "Legacy evidence was enumerated before redevelopment staging."),
    ("I01", "I02", "selected files copied/staged", "outputs/reports/copied_input_report.md", "98 files copied/verified; no raw scans", "high", "Small approved text/CSV/tree files became redevelopment inputs."),
    ("I02", "V01", "validated against saved objects", "outputs/reports/input_provenance_validation_report.md", "424 specimen branch and 77 taxa checked; Neanderthal present", "high", "Input provenance validation is a sample-accounting checkpoint."),
    ("L01", "S01", "contains saved SURFACE workspace", "outputs/reports/surface_legacy_provenance_report.md", "surface.save.Rdata inspected; modelData77 and phy77 present", "high", "Legacy SURFACE is provenance context."),
    ("L01", "O04", "contains saved OUwie evidence", "outputs/reports/saved_ouwie_results_report.md", "Legacy saved OUwie reports extracted for comparison", "medium", "Historical model evidence is not the current primary branch."),
    ("R01", "G01", "reported upstream source for landmarks", "data/README.md; manuscript methods records", "Raw scans/landmarking are scientifically upstream but not staged", "low", "Original acquisition/landmarking details remain unresolved."),
    ("G01", "G02", "entered GPA/PCA/pPCA rebuild", "outputs/reports/modern_424_gpa_pca_ppca_report.md", "424_final_morphologika_species-labels.txt and 424_final_data.csv examined", "high", "Modern 424 branch begins from exported landmark/specimen files."),
    ("T01", "G02", "provided tree for pPCA", "outputs/reports/modern_424_gpa_pca_ppca_report.md", "consensusTree_10kTrees_Primates_Version3_s77.nex examined", "high", "Tree-dependent pPCA branch."),
    ("G02", "G04", "wrote ordination trait sets", "outputs/reports/modern_424_gpa_pca_ppca_report.md", "modern_ordinary_pca_taxon_mean_shape_77.csv and modern_phylogenetic_pca_taxon_mean_shape_77.csv written", "high", "Modern trait tables are downstream outputs."),
    ("G03", "G04", "legacy trait branch compared/rebuilt", "outputs/reports/ordination_shape_input_inventory.md", "save.7.Rdata modelData423 matches 423 extant rows of model_data424.csv", "high", "Legacy branch provides comparison and reconstruction evidence."),
    ("G04", "A00", "used for size-shape diagnostics", "outputs/reports/allometry_size_shape_dashboard.html; reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Allometry size effect and size-review taxa summarized", "medium", "Allometry checkpoint is tied to trait-set and size variables."),
    ("G04", "G05", "coordinate traits residualized by size", "outputs/reports/phylo_size_corrected_model_input_preparation.md", "shape axes derived after Brownian phylogenetic GLS residualization of taxon mean Procrustes coordinates", "high", "Primary residual-shape branch depends on coordinate trait sets."),
    ("T01", "G05", "provided covariance/tree model", "outputs/reports/phylo_size_corrected_model_input_preparation.md", "tree_77_consensus.nex examined", "high", "Residualization is phylogenetic."),
    ("G05", "G06", "packaged residual model inputs", "outputs/reports/phylo_size_corrected_model_input_preparation.md", "OUwie input root and SURFACE input root written", "high", "Residual PCA/pPCA outputs become model-ready files."),
    ("B01", "B02", "audited behavior coding", "outputs/reports/asr_behavior_state_agreement_audit.md", "77 taxa audited; agreement/mixed/conflict calls reported", "high", "Behavior state matrix was checked before downstream use."),
    ("B01", "A01", "provided observed tip states", "outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md", "Locomotor collapsed6 and split7 ASR runs reported", "high", "ASR runs require tip-state coding."),
    ("T01", "A01", "provided phylogeny for ASR", "outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md", "77-tip root-conditioned BayesTraits run", "high", "BayesTraits ASR is tree-based."),
    ("A01", "A02", "converted posterior decisions to regime trees", "outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md", "Constructs OUwie-ready 77-tip regime trees using V4 root-conditioned posterior evidence", "high", "Primary OUwie regime branches are downstream of ASR."),
    ("A01", "A03", "sampled posterior regimes", "outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md", "100 samples per hypothesis; approximate marginal-node sampling", "high", "ASR posterior sensitivity derives from ASR output."),
    ("A04", "A02", "legacy graft informs harmonized branch history", "outputs/reports/asr77_neanderthal_graft_report.md", "Neanderthal inserted deterministically into legacy 76-tip regime trees; no ASR rerun", "medium", "Earlier harmonization branch is superseded by V4 ASR for current primary use."),
    ("G04", "O01", "provided full-form trait sets", "outputs/reports/ouwie_joint_grid_summary_report.md", "Trait sets: legacy_exported_pc, modern_ordinary_pca, modern_phylogenetic_pca", "high", "Full-form OUwie grid uses PC1-PC4 plus size."),
    ("A02", "O01", "provided regime trees", "outputs/reports/ouwie_joint_grid_summary_report.md", "Hypotheses env_binary, locomotor_collapsed6, locomotor_split7; decision branches max_posterior/threshold", "high", "OUwie full-form grid depends on ASR-derived regimes."),
    ("G06", "O02", "provided residual shape traits", "outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md", "Residual PCA and residual pPCA shape-only branches", "high", "Primary OUwie grid consumes residual model inputs."),
    ("A02", "O02", "provided collapsed locomotor/environment regimes", "outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md", "Primary branches across regime hypotheses and decisions", "high", "Primary matched comparison is regime-specific."),
    ("O02", "O03", "saved fits audited", "outputs/reports/ouwie_identifiability_audit.md", "Audited saved OUwie RDS/job results", "high", "Parameter diagnostics are downstream of saved model grid."),
    ("O02", "D01", "baseline and altered branches compared", "outputs/reports/primary_branch_leverage_sensitivity_input_preparation.md", "Prepared drop_neanderthalensis, drop_homo_sapiens, pool_biped_to_qwr, pool_biped_to_kwvc", "high", "Leverage sensitivity starts from primary residual pPCA branch."),
    ("A02", "D01", "baseline regime labels altered", "outputs/reports/primary_branch_leverage_sensitivity_input_preparation.md", "Tip state table and node state decisions read", "high", "Pooling/removal sensitivities alter ASR-derived regime inputs."),
    ("O02", "D02", "baseline model pair repeated across sampled ASR trees", "outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html", "OUM wins 100/100; median Delta AICc -82.64", "high", "Posterior sensitivity repeats OUM/BMS pair for the primary branch."),
    ("A03", "D02", "provided sampled regime trees", "outputs/reports/primary_branch_asr_posterior_sensitivity_input_preparation.md", "Found 100 sample dirs", "high", "Sensitivity uses generated posterior-sampled ASR branches."),
    ("O02", "D03", "baseline OUM model simulated", "outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html", "Simulation-only adequacy check for OUM models; no refitting", "high", "Adequacy depends on saved primary OUM fits."),
    ("D01", "D03", "pooled-regime OUM fits simulated", "outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html", "baseline, pool_biped_to_qwr, pool_biped_to_kwvc", "high", "Adequacy includes selected leverage branches."),
    ("O02", "D04", "residual pPCA branch rate diagnostics", "outputs/reports/rrphylo_rate_robustness_dashboard.html", "Primary residual pPCA collapsed6 max_posterior p=0.000133730", "high", "Rate diagnostics examine primary trait/regime branch."),
    ("O02", "D05", "OUwie comparison context supplied", "outputs/reports/rate_diffusion_robustness_dashboard.html", "OUwie OUM vs BMS Delta AICc=-77.87 reported", "high", "Robustness dashboard anchors interpretation to OUwie primary comparison."),
    ("D04", "D05", "rate results incorporated", "outputs/reports/rate_diffusion_robustness_dashboard.html", "Homo/Neanderthal high-rate ranks and RRphylo caution summarized", "high", "Rate dashboard contributes to diffusion robustness synthesis."),
    ("G04", "S02", "provided non-residual and legacy trait sets", "outputs/reports/surface_grid_summary.md", "Surface grid with legacy_exported_pc, modern_ordinary_pca, modern_phylogenetic_pca", "high", "SURFACE grid includes non-residual branches."),
    ("G06", "S02", "provided residual SURFACE inputs", "outputs/reports/surface_grid_summary.md", "Surface grid includes residual_pca and residual_ppca", "high", "Residual SURFACE inputs prepared alongside OUwie inputs."),
    ("T01", "S02", "provided unlabeled tree", "outputs/reports/surface_grid_summary.md", "Current 77-tip tree with biological regime labels removed", "high", "SURFACE grid is tree-based."),
    ("S01", "S02", "legacy comparison branch", "outputs/reports/surface_grid_summary.md", "legacy_surface_reproduction_log_mean_csize trait set included", "medium", "Legacy object helps anchor but exact historical comparison remains unresolved."),
    ("S02", "S03", "surface shifts annotated", "reports/17_surface_shift_manuscript_decision.md", "Primary residual pPCA final_shift_count 14; final_regime_count 11; exploratory main-text use", "high", "Annotation is downstream of SURFACE grid output."),
    ("O02", "P01", "primary model support synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Primary Delta AICc OUM-BMS = -77.87", "high", "Primary claim derives from residual pPCA OUwie grid."),
    ("O03", "P01", "diagnostics synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Model support and identifiability cautions summarized", "high", "Identifiability audit informs manuscript decision."),
    ("D01", "P01", "leverage sensitivity synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Drop/pool deltas listed", "high", "Leverage results constrain wording."),
    ("D02", "P01", "ASR posterior sensitivity synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "OUM wins 100/100; bounded sensitivity caveat", "high", "ASR uncertainty sensitivity informs confidence."),
    ("D03", "P01", "adequacy caveats synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Core adequacy failures 0; Homo-pair failures 2-3", "high", "Adequacy results constrain Homo/biped claims."),
    ("D05", "P01", "rate/diffusion caution synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "Homo and Neanderthal rate ranks 1 and 2; exploratory caution", "high", "Rate diagnostics temper interpretation."),
    ("S03", "P01", "SURFACE context synthesized", "reports/15_primary_result_interpretation_and_manuscript_decisions.md", "SURFACE treated as supplementary/exploratory", "high", "SURFACE is contextual, not confirmatory."),
    ("B01", "P01", "behavior-evidence limitations synthesized", "outputs/reports/biological_interpretation_synthesis.md", "Direct quantitative support limited; evidence tiers noted", "medium", "Behavior coding quality affects claim strength."),
    ("P01", "P02", "feeds publication artifacts", "scripts/26_build_manuscript_figures_tables_text.R; reports/19_publication_figure_table_visual_qa.md", "Publication figures/tables/text built from curated outputs", "medium", "Script-level dependency is broad; exact per-figure source map is incomplete."),
    ("A02", "P03", "regime trees visualized", "reports/23_main_text_tree_figure_redesign.md", "Source script renders ASR tree figures", "high", "Main/supplement ASR tree figures depend on regime tree artifacts."),
    ("P02", "P04", "figures/tables included in manuscript", "scripts/18_render_manuscript.R; manuscript/main_text/chapter2_manuscript.qmd", "Quarto manuscript render uses manuscript figure/table outputs", "high", "Manuscript assembly consumes publication artifacts."),
    ("P03", "P04", "tree figures included or staged for manuscript", "reports/23_main_text_tree_figure_redesign.md; manuscript/figures/", "Environment and locomotor tree figures rendered for manuscript use", "high", "ASR tree figures are publication outputs."),
    ("P02", "P05", "figure/table QA indexed", "reports/19_publication_figure_table_visual_qa.md; outputs/reports/dashboard_index.html", "Current figure QA includes figures and dashboard links", "high", "Dashboard captures publication QA status."),
    ("P04", "P05", "render status indexed", "outputs/reports/dashboard_index.html; outputs/reports/20_dashboard_system_audit.md", "Dashboard system tracks reports and workstream outputs", "high", "Dashboard is a reporting layer over manuscript preparation."),
    ("U01", "P01", "not used in current primary claims", "recursive active-tree audit", "No active dense correspondence or learned morphospace records found", "medium", "Absence finding is recorded so the graph does not invent an unsupported branch."),
]


STAGE_LABELS = {
    "legacy_staging": "Evidence Staging",
    "morphometrics": "Landmark GM / Trait Construction",
    "asr_behavior": "Behavior Coding / ASR",
    "model_fitting": "Comparative Model Fitting",
    "surface": "SURFACE Exploratory",
    "diagnostics": "Sensitivity / Robustness",
    "publication": "Publication Outputs",
    "unresolved": "Unresolved / Missing",
}


KIND_FILL = {
    "legacy_evidence_archive": "#e5e7eb",
    "inventory_operation": "#dcfce7",
    "data_staging_operation": "#dcfce7",
    "verification_checkpoint": "#fef9c3",
    "missing_or_external_source": "#fee2e2",
    "exported_primary_landmark_data": "#dbeafe",
    "geometric_morphometric_rebuild": "#dcfce7",
    "legacy_ordination_branch": "#e5e7eb",
    "analysis_ready_trait_tables": "#dbeafe",
    "phylogenetic_tree_artifact": "#dbeafe",
    "size_shape_diagnostic": "#fef9c3",
    "trait_transformation_operation": "#dcfce7",
    "analysis_ready_model_inputs": "#dbeafe",
    "behavior_coding_operation": "#dcfce7",
    "ancestral_state_reconstruction": "#dcfce7",
    "regime_tree_construction": "#dcfce7",
    "sensitivity_input_generation": "#dcfce7",
    "legacy_regime_tree_derivation": "#e5e7eb",
    "comparative_model_grid": "#ffedd5",
    "comparative_model_grid_primary": "#fed7aa",
    "model_parameter_diagnostic": "#fef9c3",
    "legacy_model_result_archive": "#e5e7eb",
    "legacy_surface_archive": "#e5e7eb",
    "exploratory_adaptive_shift_grid": "#ffedd5",
    "exploratory_result_annotation": "#fef9c3",
    "sensitivity_model_grid": "#ffedd5",
    "posterior_sensitivity_model_grid": "#ffedd5",
    "simulation_based_model_check": "#fef9c3",
    "rate_heterogeneity_diagnostic": "#fef9c3",
    "comparative_robustness_diagnostic": "#fef9c3",
    "manuscript_decision_synthesis": "#f5f3ff",
    "publication_artifact_rendering": "#f5f3ff",
    "publication_figure_rendering": "#f5f3ff",
    "manuscript_rendering": "#f5f3ff",
    "reporting_and_quality_dashboard": "#f5f3ff",
    "unresolved_absent_branch": "#fee2e2",
}


def ensure_dirs() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def write_csvs() -> None:
    node_path = DOCS_DIR / "cuboid_waitgpt_workflow_nodes.csv"
    with node_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "node_id",
                "label",
                "inferred_kind",
                "stage",
                "file_or_artifact_path",
                "description",
                "evidence",
                "confidence",
                "notes",
            ],
        )
        writer.writeheader()
        writer.writerows(NODES)

    edge_rows = []
    node_by_id = {node["node_id"]: node for node in NODES}
    for source, target, rel, evidence_file, snippet, confidence, notes in EDGES:
        s = node_by_id[source]
        t = node_by_id[target]
        edge_rows.append(
            {
                "source_id": source,
                "source_label": s["label"],
                "source_kind_inferred": s["inferred_kind"],
                "target_id": target,
                "target_label": t["label"],
                "target_kind_inferred": t["inferred_kind"],
                "relationship_label": rel,
                "evidence_file": evidence_file,
                "evidence_snippet_or_reason": snippet,
                "confidence": confidence,
                "notes": notes,
            }
        )

    edge_path = DOCS_DIR / "cuboid_waitgpt_workflow_nodes_edges.csv"
    with edge_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "source_id",
                "source_label",
                "source_kind_inferred",
                "target_id",
                "target_label",
                "target_kind_inferred",
                "relationship_label",
                "evidence_file",
                "evidence_snippet_or_reason",
                "confidence",
                "notes",
            ],
        )
        writer.writeheader()
        writer.writerows(edge_rows)


def mermaid_safe(label: str) -> str:
    return label.replace('"', "'")


def write_mermaid() -> None:
    nodes_by_stage: dict[str, list[dict[str, str]]] = {}
    for node in NODES:
        nodes_by_stage.setdefault(node["stage"], []).append(node)

    lines = [
        "%% Inferred from project records; generated by scripts/28_generate_waitgpt_workflow_audit_artifacts.py",
        "flowchart LR",
        "  classDef high fill:#e8f3ff,stroke:#2563eb,stroke-width:1px,color:#111827;",
        "  classDef medium fill:#fff7ed,stroke:#d97706,stroke-width:1px,color:#111827;",
        "  classDef low fill:#fee2e2,stroke:#dc2626,stroke-width:1px,stroke-dasharray: 5 5,color:#111827;",
        "  classDef primary fill:#fed7aa,stroke:#ea580c,stroke-width:2px,color:#111827;",
        "  classDef checkpoint fill:#fef9c3,stroke:#ca8a04,stroke-width:1px,color:#111827;",
        "  classDef unresolved fill:#fee2e2,stroke:#991b1b,stroke-width:1px,stroke-dasharray: 5 5,color:#111827;",
        "",
    ]
    for stage in [
        "legacy_staging",
        "morphometrics",
        "asr_behavior",
        "model_fitting",
        "surface",
        "diagnostics",
        "publication",
        "unresolved",
    ]:
        lines.append(f"  subgraph {stage}[{STAGE_LABELS[stage]}]")
        for node in nodes_by_stage.get(stage, []):
            conf = node["confidence"].upper()
            label = mermaid_safe(f"{node['label']}\\n[{conf}]")
            lines.append(f'    {node["node_id"]}["{label}"]')
        lines.append("  end")
        lines.append("")

    for source, target, rel, _evidence, _snippet, confidence, _notes in EDGES:
        label = mermaid_safe(rel)
        if confidence == "low":
            lines.append(f"  {source} -.->|{label} [LOW]| {target}")
        elif confidence == "medium":
            lines.append(f"  {source} -.->|{label} [MED]| {target}")
        else:
            lines.append(f"  {source} -->|{label}| {target}")
    lines.append("")

    for node in NODES:
        if node["node_id"] == "O02":
            cls = "primary"
        elif node["confidence"] == "low":
            cls = "low"
        elif node["stage"] == "unresolved":
            cls = "unresolved"
        elif "diagnostic" in node["inferred_kind"] or "checkpoint" in node["inferred_kind"]:
            cls = "checkpoint"
        elif node["confidence"] == "medium":
            cls = "medium"
        else:
            cls = "high"
        lines.append(f'  class {node["node_id"]} {cls};')

    (FIGURES_DIR / "cuboid_waitgpt_workflow_overview.mmd").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def wrap_svg_text(text: str, width: int = 26) -> list[str]:
    lines: list[str] = []
    for part in text.split("/"):
        part = part.strip()
        if not part:
            continue
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return lines[:4]


def write_svg() -> None:
    stage_order = [
        "legacy_staging",
        "morphometrics",
        "asr_behavior",
        "model_fitting",
        "surface",
        "diagnostics",
        "publication",
        "unresolved",
    ]
    x_by_stage = {
        "legacy_staging": 40,
        "morphometrics": 380,
        "asr_behavior": 720,
        "model_fitting": 1060,
        "surface": 1400,
        "diagnostics": 1740,
        "publication": 2080,
        "unresolved": 2420,
    }
    node_w = 260
    node_h = 76
    top = 150
    row_gap = 26
    max_rows = max(sum(1 for n in NODES if n["stage"] == s) for s in stage_order)
    height = top + max_rows * (node_h + row_gap) + 120
    width = 2720

    positions: dict[str, tuple[int, int]] = {}
    stage_counts: dict[str, int] = {}
    for stage in stage_order:
        stage_counts[stage] = 0
    for node in NODES:
        stage = node["stage"]
        idx = stage_counts[stage]
        stage_counts[stage] += 1
        x = x_by_stage[stage]
        y = top + idx * (node_h + row_gap)
        positions[node["node_id"]] = (x, y)

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<defs>",
        '<marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="#4b5563" /></marker>',
        '<style><![CDATA[text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;} .small{font-size:11px;fill:#374151;} .label{font-size:13px;font-weight:600;fill:#111827;} .title{font-size:26px;font-weight:700;fill:#111827;} .subtitle{font-size:13px;fill:#4b5563;} .stage{font-size:15px;font-weight:700;fill:#111827;}]]></style>',
        "</defs>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#fafafa"/>',
        '<text class="title" x="40" y="44">Cuboid Full Form Analysis: Inferred WaitGPT-Style Workflow</text>',
        '<text class="subtitle" x="40" y="70">Static SVG overview generated from project records. Solid edges = high confidence; dashed = medium/low confidence. Node color indicates artifact/operation family.</text>',
    ]

    legend_items = [
        ("data/artifact", "#dbeafe"),
        ("operation", "#dcfce7"),
        ("model/result", "#fed7aa"),
        ("checkpoint", "#fef9c3"),
        ("publication/report", "#f5f3ff"),
        ("missing/unresolved", "#fee2e2"),
    ]
    lx = 40
    ly = 95
    for label, color in legend_items:
        svg.append(f'<rect x="{lx}" y="{ly}" width="18" height="14" rx="3" fill="{color}" stroke="#9ca3af"/>')
        svg.append(f'<text class="small" x="{lx + 24}" y="{ly + 12}">{html.escape(label)}</text>')
        lx += 190

    for stage in stage_order:
        x = x_by_stage[stage] - 12
        stage_height = stage_counts[stage] * (node_h + row_gap) + 36
        svg.append(f'<rect x="{x}" y="120" width="{node_w + 24}" height="{stage_height}" rx="8" fill="#ffffff" stroke="#e5e7eb"/>')
        svg.append(f'<text class="stage" x="{x + 12}" y="144">{html.escape(STAGE_LABELS[stage])}</text>')

    node_by_id = {node["node_id"]: node for node in NODES}

    for source, target, _rel, _ev, _snippet, confidence, _notes in EDGES:
        sx, sy = positions[source]
        tx, ty = positions[target]
        x1 = sx + node_w
        y1 = sy + node_h / 2
        x2 = tx
        y2 = ty + node_h / 2
        if x2 < x1:
            x1 = sx + node_w / 2
            y1 = sy
            x2 = tx + node_w / 2
            y2 = ty
        mid = (x1 + x2) / 2
        dash = ' stroke-dasharray="8 5"' if confidence != "high" else ""
        color = "#dc2626" if confidence == "low" else ("#9ca3af" if confidence == "medium" else "#4b5563")
        svg.append(
            f'<path d="M{x1:.1f},{y1:.1f} C{mid:.1f},{y1:.1f} {mid:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="1.2"{dash} marker-end="url(#arrow)" opacity="0.62"/>'
        )

    for node in NODES:
        x, y = positions[node["node_id"]]
        fill = KIND_FILL.get(node["inferred_kind"], "#ffffff")
        stroke = "#ea580c" if node["node_id"] == "O02" else ("#dc2626" if node["confidence"] == "low" else "#9ca3af")
        stroke_w = "2.5" if node["node_id"] == "O02" else "1"
        svg.append(f'<rect x="{x}" y="{y}" width="{node_w}" height="{node_h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>')
        svg.append(f'<text class="small" x="{x + 10}" y="{y + 16}">{html.escape(node["node_id"])} | {html.escape(node["confidence"].upper())}</text>')
        for i, line in enumerate(wrap_svg_text(node["label"], 27)):
            svg.append(f'<text class="label" x="{x + 10}" y="{y + 36 + i * 15}">{html.escape(line)}</text>')

    svg.append("</svg>")
    (FIGURES_DIR / "cuboid_waitgpt_workflow_overview.svg").write_text(
        "\n".join(svg) + "\n", encoding="utf-8"
    )


def markdown_stage_inventory() -> str:
    stage_map: dict[str, list[dict[str, str]]] = {}
    for node in NODES:
        stage_map.setdefault(node["stage"], []).append(node)
    lines = []
    for stage in [
        "legacy_staging",
        "morphometrics",
        "asr_behavior",
        "model_fitting",
        "surface",
        "diagnostics",
        "publication",
        "unresolved",
    ]:
        lines.append(f"### {STAGE_LABELS[stage]}")
        for node in stage_map.get(stage, []):
            lines.append(
                f"- `{node['node_id']}` **{node['label']}** ({node['inferred_kind']}, {node['confidence']}): "
                f"{node['description']} Evidence: `{node['evidence']}`. Artifacts: `{node['file_or_artifact_path']}`."
            )
        lines.append("")
    return "\n".join(lines)


def write_markdown() -> None:
    audit = f"""# Cuboid WaitGPT Workflow Audit

Date: 2026-06-01

Project root: `{PROJECT_ROOT}`

Audit mode: read-only forensic workflow reconstruction. I did not rerun GPA, BayesTraits, OUwie, SURFACE, RRphylo, model adequacy simulations, Quarto rendering, or any other expensive analysis. The generated files here are audit/visualization artifacts only.

Software environment used for this audit artifact generation:

- Shell context: zsh on local macOS workspace.
- Python used to generate these audit artifacts: Python 3.14.3 at `/opt/homebrew/bin/python3`.
- R availability checked only for environment recording: Rscript 4.4.3.
- Existing project reports record the analysis environments that produced the scientific outputs, for example `outputs/reports/modern_424_gpa_pca_ppca_report.md` and `outputs/reports/ouwie_identifiability_audit.md`.

## Files Examined

This audit used the project governance/status files, focused prompts, selected config files, scripts, generated reports, dashboards, tables, model directories, manuscript folders, and output inventories. The most important evidence records were:

- `PROJECT_STATUS.md`
- `AGENTS.md`
- `../.codex/prompts/03_methods_reproducibility_auditor.md`
- `../.codex/prompts/04_shape_analysis_reviewer.md`
- `config/analysis_plan.yml`
- `config/model_branches.yml`
- `data/README.md`
- `outputs/reports/input_file_inventory_report.md`
- `outputs/reports/copied_input_report.md`
- `outputs/reports/input_provenance_validation_report.md`
- `outputs/reports/ordination_shape_input_inventory.md`
- `outputs/reports/pca_ppca_rebuild_report.md`
- `outputs/reports/modern_424_gpa_pca_ppca_report.md`
- `outputs/reports/phylo_size_corrected_model_input_preparation.md`
- `outputs/reports/model_branch_preparation_report.md`
- `outputs/reports/asr77_neanderthal_graft_report.md`
- `outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md`
- `outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md`
- `outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md`
- `outputs/reports/ouwie_joint_grid_summary_report.md`
- `outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md`
- `outputs/reports/ouwie_identifiability_audit.md`
- `outputs/reports/surface_legacy_provenance_report.md`
- `outputs/reports/surface_grid_summary.md`
- `reports/17_surface_shift_manuscript_decision.md`
- `outputs/reports/primary_branch_leverage_sensitivity_dashboard.html`
- `outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html`
- `outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html`
- `outputs/reports/rrphylo_rate_robustness_dashboard.html`
- `outputs/reports/rate_diffusion_robustness_dashboard.html`
- `outputs/reports/asr_tip_state_coding_matrix_audit.md`
- `outputs/reports/asr_behavior_state_agreement_audit.md`
- `outputs/reports/asr_tip_state_publication_evidence_framework.md`
- `outputs/reports/biological_interpretation_synthesis.md`
- `reports/15_primary_result_interpretation_and_manuscript_decisions.md`
- `reports/19_publication_figure_table_visual_qa.md`
- `reports/23_main_text_tree_figure_redesign.md`
- `outputs/reports/dashboard_index.html`
- selected scripts in `scripts/`, especially `07c_modern_424_gpa_pca_ppca.R`, `13a_run_allometry_size_shape_models.R`, `13b_prepare_phylogenetic_size_corrected_trait_sets.R`, `13c_prepare_size_corrected_model_inputs.R`, `13d_build_ouwie_size_corrected_shape_grid.R`, `09u_run_bayestraits_77_locomotor_root_conditioned_20M.py`, `09s_construct_asr_v4_conditioned_regime_branches.py`, `09w_generate_asr_posterior_sampled_regime_trees.py`, `11d_run_surface_grid_job.R`, `11e_run_surface_grid_controller.py`, `21d_run_primary_branch_targeted_model_adequacy.R`, `23b_summarize_primary_branch_asr_posterior_sensitivity.R`, `24a_integrate_primary_evidence_for_manuscript.R`, `26_build_manuscript_figures_tables_text.R`, `26c_polish_publication_figures_tables.R`, `18_render_manuscript.R`, and `27_update_dashboard_system.py`.

## Concise Inventory

The redevelopment tree is dominated by executable R/Python scripts, CSV/RDS outputs, markdown/html reports, publication figures, and manuscript sources. A file-type inventory of the full project found thousands of artifacts, including about 372 `.R` files, 144 `.py` files, 2597 `.csv` files, 897 `.rds` files, 318 `.md` files, 120 `.Rmd` files, 66 `.pdf` files, 28 `.json` files, and 31 `.sh` files. No `.ipynb` notebooks were found in `CUBOID_CH2_REDEVELOPMENT`.

Major active output buckets in `CUBOID_CH2_REDEVELOPMENT` include:

- `data/analysis_ready/`: model-ready trait tables, tree files, behavior coding, and branch-specific inputs.
- `data/processed/`: modern 424 GPA outputs, including `modern_424_gpa_coordinates.csv` and `modern_424_gpagen_result.rds`.
- `outputs/models/`: saved OUwie and SURFACE model fits.
- `outputs/tables/`: model comparison tables, diagnostics, manifests, and sensitivity summaries.
- `outputs/figures/`: diagnostic figures, ASR figures, model-support plots, adequacy plots, rate plots, and SURFACE context plots.
- `outputs/reports/`: generated audit reports, dashboards, and workstream summaries.
- `manuscript/figures/`, `manuscript/tables/`, and `manuscript/main_text/`: publication-facing artifacts and Quarto sources.

I did not dump the full path list because the useful workflow evidence is concentrated in the reports, scripts, configs, and manifests listed above.

## Executive Summary

The project records support a multi-branch workflow centered on landmark-based geometric morphometrics and phylogenetic comparative modeling. The current primary branch is:

1. Legacy/exported landmark and metadata evidence is staged and validated.
2. A modern 424-specimen, 77-taxon GPA/PCA/pPCA branch is rebuilt for proximal/distal cuboid articular-facet landmarks.
3. Taxon mean Procrustes coordinates are phylogenetically size-corrected by residualizing shape on `mean_log_csize`.
4. Residual PCA/pPCA axes, especially residual pPCA PC1-PC4, are packaged for OUwie and SURFACE.
5. Behavior coding and root-conditioned BayesTraits ASR produce locomotor/environment regime branches.
6. OUwie matched model grids compare BM1, BMS, OU1, and OUM. The primary residual pPCA locomotor branch favors OUM over BMS.
7. Leverage, ASR posterior-sampling, model adequacy, rate/diffusion, and SURFACE analyses provide robustness checks and cautionary context.
8. Publication scripts and Quarto sources assemble figures, tables, dashboards, manuscript text, and supplement artifacts.

I did not find active dense-correspondence, functional-map, common-basis learning, reconstruction, mesh-repair, learned-morphospace, PyTorch checkpoint, or mesh-processing branches in `CUBOID_CH2_REDEVELOPMENT`. That absence is represented as an unresolved/absent branch, not converted into a claim that such work never existed elsewhere.

## Inferred Operation Vocabulary

The following operation vocabulary was inferred inductively from observed project records:

- **Legacy evidence inventory**: scanning `PROJECT_1/` for candidate text, CSV, tree, saved-object, and manuscript evidence. Evidence: `outputs/reports/input_file_inventory_report.md`.
- **Approved input staging**: copying or verifying small legacy inputs into `data/` while preserving provenance and avoiding raw scans. Evidence: `outputs/reports/copied_input_report.md`, `data/README.md`.
- **Specimen/taxon branch reconciliation**: checking 423/76 and 424/77 branches, including Neanderthal inclusion. Evidence: `outputs/reports/input_provenance_validation_report.md`.
- **Landmark/GPA redevelopment**: rebuilding GPA and ordination from exported 424-specimen landmark data. Evidence: `outputs/reports/modern_424_gpa_pca_ppca_report.md`.
- **Legacy ordination comparison**: using saved R objects and exported PC files to compare and reconstruct legacy PC/bgPCA branches. Evidence: `outputs/reports/ordination_shape_input_inventory.md`, `outputs/reports/pca_ppca_rebuild_report.md`.
- **Phylogenetic size residualization**: Brownian phylogenetic GLS residualization of taxon mean Procrustes coordinates against size, then residual PCA/pPCA. Evidence: `outputs/reports/phylo_size_corrected_model_input_preparation.md`.
- **Behavior evidence tiering**: building and auditing locomotor/environment tip coding with source-quality tiers. Evidence: `outputs/reports/asr_tip_state_publication_evidence_framework.md`.
- **Root-conditioned ancestral-state reconstruction**: BayesTraits V4 ASR under fixed root assumptions for locomotor/environment hypotheses. Evidence: `outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md`.
- **Regime tree construction**: converting ASR posteriors into OUwie-ready regime trees and form files. Evidence: `outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md`.
- **Posterior-sampled regime sensitivity**: generating approximate posterior-sampled ASR branch sets for repeated OUwie comparisons. Evidence: `outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md`.
- **Matched OUwie model comparison**: fitting BM1/BMS/OU1/OUM on matched trait/regime inputs. Evidence: `outputs/reports/ouwie_joint_grid_summary_report.md`, `outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md`.
- **Model identifiability/parameter audit**: reading saved OUwie fits and summarizing parameter/model-selection diagnostics. Evidence: `outputs/reports/ouwie_identifiability_audit.md`.
- **Sensitivity model grids**: taxon removal, regime pooling, and ASR posterior-sampling branches for the primary result. Evidence: primary branch sensitivity dashboards and input-preparation reports.
- **Simulation-based adequacy checking**: simulating from selected OUM fits without refitting to evaluate fit diagnostics. Evidence: `outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html`.
- **Rate/diffusion robustness diagnostics**: RRphylo and diffusion/phylolm-style bounded checks used to qualify the OUwie result. Evidence: `outputs/reports/rrphylo_rate_robustness_dashboard.html`, `outputs/reports/rate_diffusion_robustness_dashboard.html`.
- **Exploratory SURFACE shift detection**: fitting/annotating SURFACE branches as context, not confirmatory support. Evidence: `outputs/reports/surface_grid_summary.md`, `reports/17_surface_shift_manuscript_decision.md`.
- **Publication artifact rendering**: building figures, tables, manuscript text, dashboards, and visual QA artifacts. Evidence: `scripts/26_build_manuscript_figures_tables_text.R`, `scripts/18_render_manuscript.R`, `scripts/27_update_dashboard_system.py`, and related reports.

## Inferred Workflow By Stage

{markdown_stage_inventory()}

## Major Dependencies And Evidence

The machine-readable dependency table is `docs/cuboid_waitgpt_workflow_nodes_edges.csv`. Important high-confidence dependencies include:

- `PROJECT_1/` -> legacy inventory -> staged redevelopment inputs, supported by the input inventory and copied-input reports.
- `424_final_morphologika_species-labels.txt` and `424_final_data.csv` -> modern 424 GPA/PCA/pPCA, supported by `outputs/reports/modern_424_gpa_pca_ppca_report.md`.
- Modern ordination trait sets + 77-tip tree -> phylogenetic size residualization, supported by `outputs/reports/phylo_size_corrected_model_input_preparation.md`.
- Behavior coding + 77-tip tree -> BayesTraits ASR -> ASR-derived OUwie regime branches, supported by the BayesTraits diagnostics and ASR-to-OUwie regime branch report.
- Residual shape model inputs + ASR-derived regime branches -> primary OUwie residual-shape grid, supported by `outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md`.
- Primary OUwie residual-shape grid -> leverage sensitivity, ASR posterior sensitivity, model adequacy, rate/diffusion diagnostics, and primary manuscript synthesis, supported by the named dashboards and `reports/15_primary_result_interpretation_and_manuscript_decisions.md`.
- SURFACE grid -> biological annotation -> supplementary/exploratory manuscript context, supported by `outputs/reports/surface_grid_summary.md` and `reports/17_surface_shift_manuscript_decision.md`.
- Primary synthesis + curated outputs -> publication figures/tables -> Quarto manuscript/supplement -> dashboard/QA system, supported by scripts 18, 26, 26c, 27 and the publication QA reports.

Medium-confidence dependencies are mainly places where scripts or reports imply a relationship but no complete per-figure or per-output provenance map exists. Low-confidence dependencies are reserved for scientifically upstream but unstaged raw scan/mesh/landmarking source records.

## Branches, Repeated Experiments, Legacy Analyses, And Unclear Provenance

- **423/76 legacy branch versus 424/77 redevelopment branch**: The records distinguish legacy extant-only 423/76 files from the current 424/77 Neanderthal-inclusive branch. Evidence: `outputs/reports/input_provenance_validation_report.md` and `outputs/reports/ordination_shape_input_inventory.md`.
- **Legacy exported PC/bgPCA branch**: bgPCA/form-model outputs appear as a separate legacy or visualization branch, not the primary residual pPCA branch. Evidence: `outputs/reports/ordination_shape_input_inventory.md`.
- **Full-form OUwie grid versus residual-shape OUwie grid**: The full-form grid includes size plus PC1-PC4, while the primary publication branch uses residual shape axes after size correction. Evidence: `outputs/reports/ouwie_joint_grid_summary_report.md` and `outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md`.
- **Environment, collapsed locomotor, and split locomotor regime hypotheses**: These are repeated regime branches produced from ASR decisions. Evidence: `outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md`.
- **Max-posterior and threshold/inherit ASR decision branches**: These are repeated branch-construction decisions for OUwie inputs. Evidence: `outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md`.
- **Primary sensitivity branches**: Drop Neanderthal, drop Homo sapiens, pool Biped to Qwr, and pool Biped to Kw-Vc. Evidence: `outputs/reports/primary_branch_leverage_sensitivity_input_preparation.md` and the leverage dashboard.
- **ASR posterior-sampled sensitivity**: 100 approximate posterior-sampled collapsed-locomotor regime tree sets. Evidence: `outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md` and `outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html`.
- **SURFACE branch**: Both legacy saved SURFACE evidence and current surface grids exist, but manuscript governance treats SURFACE as exploratory context. Evidence: `outputs/reports/surface_legacy_provenance_report.md`, `outputs/reports/surface_grid_summary.md`, and `reports/17_surface_shift_manuscript_decision.md`.
- **Publication figure numbering variants**: Multiple `Fig*` output names exist in `manuscript/figures/`, suggesting iterative figure assembly and renumbering. A per-figure source map would clarify which figure is authoritative.
- **Dense correspondence / learned morphospace**: No active branch was found in the redevelopment tree, despite the user warning that such workflows might exist. This remains an absence finding for the audited records.

## Verification Checkpoints Represented In The Graph

- Input sample/taxon accounting: `V01`.
- Legacy versus modern ordination checks: `G03` and `G02`.
- Size/allometry diagnostics: `A00`.
- Behavior coding evidence and state agreement: `B01` and `B02`.
- ASR diagnostics and low-support node records: `A01`.
- OUwie identifiability and parameter audit: `O03`.
- Primary leverage, ASR posterior, adequacy, and rate/diffusion diagnostics: `D01` through `D05`.
- SURFACE warning/exploratory context: `S03`.
- Publication figure/table QA and dashboard indexing: `P05`.

## Coverage Validation

The graph covers the major active analysis families and output directories:

- `data/analysis_ready/` is represented by staged inputs, ordination trait sets, residual model inputs, behavior coding, tree files, and ASR/OUwie branch directories.
- `data/processed/` is represented by the modern 424 GPA node.
- `outputs/models/` is represented by OUwie full-form, OUwie residual-shape, SURFACE, and sensitivity/model-adequacy nodes.
- `outputs/tables/` is represented by inventory manifests, ASR outputs, OUwie comparisons, sensitivity summaries, diagnostics, and publication source tables.
- `outputs/figures/` is represented through diagnostic, ASR, model-support, adequacy, rate/diffusion, SURFACE, and publication build nodes.
- `outputs/reports/` is represented through evidence/checkpoint nodes and the dashboard/reporting node.
- `manuscript/figures/`, `manuscript/tables/`, `manuscript/main_text/`, and `manuscript/supplement/` are represented by publication rendering and manuscript assembly nodes.

I did not represent every log file as a separate node. The log-heavy output directories are grouped under their corresponding grid/sensitivity operations because the logs are execution evidence rather than distinct scientific outputs.

## What I Could Not Reconstruct Reliably

- The exact original raw scan/mesh acquisition files and original landmarking software environment are not staged in the active redevelopment workspace. The project records require final wording confirmation for Stratovan Checkpoint versus IDAV landmarking evidence.
- The exact historical package versions for legacy R/SURFACE/OUwie analyses remain unresolved unless future source evidence is found.
- The exact per-figure source map for every current `manuscript/figures/Fig*.png` file is incomplete because figure numbering and polishing have iterated.
- The current active records do not support a dense-correspondence, functional-map, mesh-repair, common-basis learning, reconstruction, residual-map, or learned-morphospace workflow. If that work exists outside the audited folders, it needs a manifest or path pointer.
- Full phylogenetic uncertainty propagation was not inferred because the current primary records use a consensus tree plus ASR posterior sensitivity, not posterior tree reanalysis.
- SURFACE remains exploratory; I could reconstruct SURFACE grid and annotation dependencies, but not a confirmatory claim pipeline.
- Some medium-confidence publication edges remain broad because scripts and reports aggregate multiple outputs without a complete file-by-file provenance declaration.

## Assumptions

- All new audit outputs are written relative to `CUBOID_CH2_REDEVELOPMENT/`, following the project startup instructions.
- `PROJECT_1/` is read-only evidence and was not modified.
- Existing generated reports are accepted as project records but are interpreted separately from executable code.
- Confidence labels mean: high = direct code/report/file evidence supports the dependency; medium = multiple clues support the dependency but a direct per-artifact link is missing; low = plausible scientific upstream relationship but weak or absent project-file evidence.
- The graph intentionally emphasizes publication-relevant active redevelopment outputs and collapses thousands of execution logs, job files, and minor reports into stage-level nodes.

## Recommended Provenance Improvements

1. Add `analysis_manifest.json` or `workflow.yaml` with one entry per stage: stage id, description, command, script, inputs, outputs, expected row/taxon counts, package environment, and date run.
2. Add lightweight IO headers to every analysis script, for example `# inputs:` and `# outputs:` blocks that can be parsed automatically.
3. Maintain a figure/table source map: manuscript figure/table id, source script, input tables/models, output path, last generated date, and status (`current`, `superseded`, `draft`).
4. Record a raw-source manifest for scans, mesh files, landmark files, and landmarking software evidence, even if the raw files remain external or read-only.
5. Store model-grid manifests with one row per fitted job, including trait set, tree/regime file, model type, seed, command, output RDS, log, success/failure state, and downstream summary table.
6. Add QC checkpoint records as machine-readable tables: specimen counts, landmark coverage, taxon matching, size outliers, ASR low-support nodes, model convergence/identifiability, adequacy failures, rate-leverage flags, and figure visual-QA status.
7. Add a small DAG extraction utility that reads the script IO headers and emits nodes/edges automatically, then compares the resulting graph against `manuscript/figures`, `manuscript/tables`, and `outputs/reports` to find orphan artifacts.
8. Tag superseded outputs rather than relying on filename variants. A `status: superseded/current` field would make manuscript figure provenance much clearer.
9. Keep an author-facing claim ledger that links each manuscript claim to the exact analysis node, result table, figure, diagnostic caveat, citation source, and author approval status.

## Deliverables Created By This Audit

- `docs/cuboid_waitgpt_workflow_audit.md`
- `docs/cuboid_waitgpt_workflow_nodes.csv`
- `docs/cuboid_waitgpt_workflow_nodes_edges.csv`
- `figures/cuboid_waitgpt_workflow_overview.mmd`
- `figures/cuboid_waitgpt_workflow_overview.svg`
- `figures/cuboid_waitgpt_workflow_interactive.html`

The static SVG was generated directly from the node/edge registry because neither Graphviz `dot` nor Mermaid CLI `mmdc` was available in the local environment.
"""
    (DOCS_DIR / "cuboid_waitgpt_workflow_audit.md").write_text(audit, encoding="utf-8")


def write_interactive_html() -> None:
    node_json = json.dumps(NODES, indent=2)
    edge_rows = []
    node_by_id = {node["node_id"]: node for node in NODES}
    for source, target, rel, evidence_file, snippet, confidence, notes in EDGES:
        edge_rows.append(
            {
                "source_id": source,
                "source_label": node_by_id[source]["label"],
                "target_id": target,
                "target_label": node_by_id[target]["label"],
                "relationship_label": rel,
                "evidence_file": evidence_file,
                "evidence_snippet_or_reason": snippet,
                "confidence": confidence,
                "notes": notes,
            }
        )
    edge_json = json.dumps(edge_rows, indent=2)
    mermaid_text = (FIGURES_DIR / "cuboid_waitgpt_workflow_overview.mmd").read_text(encoding="utf-8")
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cuboid WaitGPT Workflow</title>
  <style>
    :root {{ color-scheme: light; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    body {{ margin: 0; background: #f8fafc; color: #111827; }}
    header {{ padding: 20px 28px; background: #ffffff; border-bottom: 1px solid #e5e7eb; }}
    h1 {{ margin: 0 0 6px; font-size: 24px; }}
    p {{ margin: 4px 0; color: #4b5563; }}
    main {{ display: grid; grid-template-columns: minmax(760px, 1fr) 420px; gap: 16px; padding: 16px; }}
    .panel {{ background: #ffffff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px; overflow: auto; }}
    .mermaid {{ min-width: 1100px; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 12px; }}
    th, td {{ text-align: left; border-bottom: 1px solid #e5e7eb; padding: 7px; vertical-align: top; }}
    th {{ position: sticky; top: 0; background: #f9fafb; z-index: 1; }}
    tr {{ cursor: pointer; }}
    tr:hover {{ background: #f3f4f6; }}
    .badge {{ display: inline-block; padding: 2px 6px; border-radius: 999px; font-size: 11px; font-weight: 700; }}
    .high {{ background: #dbeafe; color: #1d4ed8; }}
    .medium {{ background: #ffedd5; color: #9a3412; }}
    .low {{ background: #fee2e2; color: #991b1b; }}
    code {{ background: #f3f4f6; padding: 1px 4px; border-radius: 4px; }}
    #detail {{ white-space: pre-wrap; font-size: 13px; line-height: 1.4; }}
    @media (max-width: 1100px) {{ main {{ grid-template-columns: 1fr; }} }}
  </style>
  <script type="module">
    import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
    mermaid.initialize({{ startOnLoad: true, securityLevel: "loose", theme: "base" }});
  </script>
</head>
<body>
  <header>
    <h1>Cuboid WaitGPT Workflow</h1>
    <p>Inferred from project records on 2026-06-01. Click a node or edge row to inspect evidence and confidence.</p>
  </header>
  <main>
    <section class="panel">
      <div class="mermaid">
{html.escape(mermaid_text)}
      </div>
    </section>
    <aside class="panel">
      <h2>Details</h2>
      <div id="detail">Select a row below.</div>
    </aside>
    <section class="panel">
      <h2>Nodes</h2>
      <table id="nodes"></table>
    </section>
    <section class="panel">
      <h2>Edges</h2>
      <table id="edges"></table>
    </section>
  </main>
  <script>
    const nodes = {node_json};
    const edges = {edge_json};
    const detail = document.getElementById("detail");
    function badge(conf) {{
      return `<span class="badge ${{conf}}">${{conf.toUpperCase()}}</span>`;
    }}
    function setDetail(title, rows) {{
      detail.innerHTML = `<strong>${{title}}</strong>\\n\\n` + rows.map(([k, v]) => `<strong>${{k}}:</strong> ${{String(v).replaceAll("<","&lt;")}}`).join("\\n");
    }}
    function renderNodes() {{
      const table = document.getElementById("nodes");
      table.innerHTML = "<thead><tr><th>ID</th><th>Label</th><th>Stage</th><th>Confidence</th></tr></thead><tbody></tbody>";
      const body = table.querySelector("tbody");
      for (const n of nodes) {{
        const tr = document.createElement("tr");
        tr.innerHTML = `<td><code>${{n.node_id}}</code></td><td>${{n.label}}</td><td>${{n.stage}}</td><td>${{badge(n.confidence)}}</td>`;
        tr.onclick = () => setDetail(`Node ${{n.node_id}}: ${{n.label}}`, Object.entries(n));
        body.appendChild(tr);
      }}
    }}
    function renderEdges() {{
      const table = document.getElementById("edges");
      table.innerHTML = "<thead><tr><th>Source</th><th>Relation</th><th>Target</th><th>Confidence</th></tr></thead><tbody></tbody>";
      const body = table.querySelector("tbody");
      for (const e of edges) {{
        const tr = document.createElement("tr");
        tr.innerHTML = `<td><code>${{e.source_id}}</code> ${{e.source_label}}</td><td>${{e.relationship_label}}</td><td><code>${{e.target_id}}</code> ${{e.target_label}}</td><td>${{badge(e.confidence)}}</td>`;
        tr.onclick = () => setDetail(`Edge ${{e.source_id}} -> ${{e.target_id}}`, Object.entries(e));
        body.appendChild(tr);
      }}
    }}
    renderNodes();
    renderEdges();
  </script>
</body>
</html>
"""
    (FIGURES_DIR / "cuboid_waitgpt_workflow_interactive.html").write_text(
        html_doc, encoding="utf-8"
    )


def main() -> None:
    ensure_dirs()
    write_csvs()
    write_mermaid()
    write_svg()
    write_markdown()
    write_interactive_html()
    print("Generated WaitGPT workflow audit artifacts:")
    for path in [
        DOCS_DIR / "cuboid_waitgpt_workflow_audit.md",
        DOCS_DIR / "cuboid_waitgpt_workflow_nodes.csv",
        DOCS_DIR / "cuboid_waitgpt_workflow_nodes_edges.csv",
        FIGURES_DIR / "cuboid_waitgpt_workflow_overview.mmd",
        FIGURES_DIR / "cuboid_waitgpt_workflow_overview.svg",
        FIGURES_DIR / "cuboid_waitgpt_workflow_interactive.html",
    ]:
        print(f"- {path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
