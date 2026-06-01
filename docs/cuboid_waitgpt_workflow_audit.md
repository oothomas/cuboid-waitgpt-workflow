# Cuboid WaitGPT Workflow Audit

Date: 2026-06-01

Project root: `/Users/oshanethomas/Desktop/CUBOID STUDY I/CUBOID_CH2_REDEVELOPMENT`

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

### Evidence Staging
- `L01` **Legacy project archive** (legacy_evidence_archive, high): Read-only legacy scripts, exported CSV/tree files, saved R objects, and manuscript evidence used to reconstruct the inherited workflow. Evidence: `CUBOID_CH2_REDEVELOPMENT/AGENTS.md; outputs/reports/input_file_inventory_report.md; outputs/reports/surface_legacy_provenance_report.md`. Artifacts: `../PROJECT_1/`.
- `I01` **Legacy input inventory** (inventory_operation, high): Enumerated candidate legacy text, CSV, and tree inputs for redevelopment staging. Evidence: `outputs/reports/input_file_inventory_report.md`. Artifacts: `scripts/01_inventory_legacy_inputs.R; outputs/tables/input_file_manifest.csv`.
- `I02` **Copied/staged approved inputs** (data_staging_operation, high): Copied small approved legacy evidence into redevelopment data folders while preserving provenance. Evidence: `outputs/reports/copied_input_report.md; data/README.md`. Artifacts: `scripts/03_copy_or_link_exported_primary_data.R; data/`.
- `V01` **Input provenance and sample accounting** (verification_checkpoint, high): Validated 423/76 legacy and 424/77 Neanderthal-inclusive branches and checked saved objects against staged files. Evidence: `outputs/reports/input_provenance_validation_report.md`. Artifacts: `scripts/04_validate_specimen_metadata.R; outputs/reports/input_provenance_validation_report.md`.

### Landmark GM / Trait Construction
- `G01` **424 landmark/specimen exports** (exported_primary_landmark_data, high): Modern 424-specimen articular-facet landmark/metadata inputs used for GPA and ordination redevelopment. Evidence: `outputs/reports/modern_424_gpa_pca_ppca_report.md`. Artifacts: `data/analysis_ready/424_final_morphologika_species-labels.txt; data/analysis_ready/424_final_data.csv`.
- `G02` **Modern 424 GPA/PCA/pPCA** (geometric_morphometric_rebuild, high): Rebuilt generalized Procrustes analysis, ordinary PCA, and phylogenetic PCA trait sets for the 77-taxon branch. Evidence: `outputs/reports/modern_424_gpa_pca_ppca_report.md`. Artifacts: `scripts/07c_modern_424_gpa_pca_ppca.R; data/processed/modern_424_gpagen_result.rds`.
- `G03` **Legacy 423/76 ordination branch** (legacy_ordination_branch, high): Legacy GPA/PCA/bgPCA evidence branch for reconstruction and comparison rather than the current primary branch. Evidence: `outputs/reports/ordination_shape_input_inventory.md; outputs/reports/pca_ppca_rebuild_report.md`. Artifacts: `scripts/07a_inventory_shape_ordination_inputs.R; data/exported_primary/`.
- `G04` **Ordination trait sets** (analysis_ready_trait_tables, high): Taxon mean shape, ordinary PCA, pPCA, and Procrustes-coordinate trait tables used by downstream comparative models. Evidence: `outputs/reports/pca_ppca_rebuild_report.md; outputs/reports/modern_424_gpa_pca_ppca_report.md`. Artifacts: `data/analysis_ready/ordination_trait_sets/`.
- `A00` **Allometry and size-QC screen** (size_shape_diagnostic, medium): Tested size-shape association, screened size outliers, and provided diagnostics motivating residual shape analyses. Evidence: `reports/15_primary_result_interpretation_and_manuscript_decisions.md; outputs/reports/allometry_size_shape_dashboard.html; outputs/reports/dashboard_shape_allometry.html`. Artifacts: `scripts/13a_run_allometry_size_shape_models.R; outputs/reports/allometry_size_shape_dashboard.html; outputs/tables/allometry_*; outputs/figures/allometry_*`.
- `G05` **Phylogenetic size residualization** (trait_transformation_operation, high): Regressed taxon mean Procrustes coordinates on mean_log_csize under Brownian phylogenetic GLS, then rebuilt residual PCA/pPCA axes. Evidence: `outputs/reports/phylo_size_corrected_model_input_preparation.md; reports/15_primary_result_interpretation_and_manuscript_decisions.md`. Artifacts: `scripts/13b_prepare_phylogenetic_size_corrected_trait_sets.R`.
- `G06` **Residual shape model inputs** (analysis_ready_model_inputs, high): OUwie and SURFACE-ready residual PCA/pPCA PC1-PC4 trait files and manifests. Evidence: `outputs/reports/phylo_size_corrected_model_input_preparation.md`. Artifacts: `scripts/13c_prepare_size_corrected_model_inputs.R; data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/`.

### Behavior Coding / ASR
- `T01` **77-tip consensus phylogeny** (phylogenetic_tree_artifact, high): Current 77-terminal consensus tree including Homo_sapiens_neanderthalensis. Evidence: `config/model_branches.yml; outputs/reports/phylo_size_corrected_model_input_preparation.md`. Artifacts: `data/analysis_ready/branch_77_neanderthal/tree_77_consensus.nex`.
- `B01` **Behavior coding and evidence tiers** (behavior_coding_operation, high): Built tip-state coding matrix and publication evidence tiers for locomotor/environment states. Evidence: `outputs/reports/asr_tip_state_coding_matrix_audit.md; outputs/reports/asr_tip_state_publication_evidence_framework.md`. Artifacts: `scripts/09v_build_behavior_coding_matrix.py; data/behavior_coding/`.
- `B02` **Behavior state agreement audit** (verification_checkpoint, high): Audited behavior-state agreement and flagged taxa with mixed or possible-conflict evidence. Evidence: `outputs/reports/asr_behavior_state_agreement_audit.md`. Artifacts: `scripts/09x_audit_behavior_state_agreement.py; outputs/reports/asr_behavior_state_agreement_audit.md`.
- `A01` **BayesTraits root-conditioned ASR** (ancestral_state_reconstruction, high): Root-conditioned BayesTraits V4 ASR for environment and locomotor hypotheses on the 77-tip branch. Evidence: `outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md`. Artifacts: `scripts/09u_run_bayestraits_77_locomotor_root_conditioned_20M.py; outputs/tables/bayestraits_77_root_conditioned_*`.
- `A02` **ASR-to-OUwie regime branches** (regime_tree_construction, high): Converted ASR posterior decisions into OUwie-ready regime trees and trait files for environment, collapsed locomotor, and split locomotor hypotheses. Evidence: `outputs/reports/asr_v4_conditioned_to_ouwie_regime_branches.md`. Artifacts: `scripts/09s_construct_asr_v4_conditioned_regime_branches.py; data/analysis_ready/model_branches/ouwie_77_asr_v4_conditioned_current_5Menv_20Mloc_regime_branches/`.
- `A03` **Posterior-sampled ASR regime trees** (sensitivity_input_generation, high): Generated 100 approximate posterior-sampled collapsed-locomotor regime tree sets for sensitivity testing. Evidence: `outputs/reports/asr_v4_conditioned_posterior_sampled_regime_trees.md`. Artifacts: `scripts/09w_generate_asr_posterior_sampled_regime_trees.py; data/analysis_ready/model_branches/ouwie_77_asr_v4_conditioned_posterior_sampled_regime_branches/`.
- `A04` **Deterministic legacy ASR graft** (legacy_regime_tree_derivation, high): Inserted Neanderthal into legacy 76-tip node-labelled regime trees as a harmonization/provenance branch. Evidence: `outputs/reports/asr77_neanderthal_graft_report.md`. Artifacts: `scripts/08d_graft_neanderthal_asr_trees.R; data/analysis_ready/model_branches/asr_77_harmonized/`.

### Comparative Model Fitting
- `O01` **OUwie full-form PC grid** (comparative_model_grid, high): Matched BM1/BMS/OU1/OUM grid across legacy-exported, ordinary PCA, and pPCA trait branches and regime hypotheses. Evidence: `outputs/reports/ouwie_joint_grid_summary_report.md`. Artifacts: `outputs/models/ouwie_joint_grid_pc1_pc4/; outputs/tables/ouwie_joint_grid_*`.
- `O02` **OUwie residual-shape grid** (comparative_model_grid_primary, high): Primary matched model comparison for residual shape PC1-PC4; residual pPCA locomotor OUM is favored over BMS in the primary branch. Evidence: `outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md; reports/15_primary_result_interpretation_and_manuscript_decisions.md`. Artifacts: `scripts/13d_build_ouwie_size_corrected_shape_grid.R; outputs/models/ouwie_size_corrected_shape_grid/; outputs/tables/ouwie_size_corrected_shape_grid_*`.
- `O03` **OUwie identifiability audit** (model_parameter_diagnostic, high): Audited saved OUwie model fits, parameter estimates, model selection, and identifiability diagnostics without rerunning the grid. Evidence: `outputs/reports/ouwie_identifiability_audit.md`. Artifacts: `scripts/14b_build_ouwie_identifiability_dashboard.R; outputs/reports/ouwie_identifiability_audit.md`.
- `O04` **Legacy saved OUwie results** (legacy_model_result_archive, medium): Legacy saved OUwie model evidence used for comparison and historical reconstruction, not the current primary branch. Evidence: `outputs/reports/saved_ouwie_results_report.md; outputs/reports/saved_ouwie_table2_2_candidate_search_report.md`. Artifacts: `outputs/reports/saved_ouwie_results_report.md; PROJECT_1/`.

### SURFACE Exploratory
- `S01` **Legacy SURFACE saved state** (legacy_surface_archive, high): Saved legacy SURFACE workspace with 77-tip model data and threshold objects. Evidence: `outputs/reports/surface_legacy_provenance_report.md`. Artifacts: `../PROJECT_1/**/surface.save.Rdata; outputs/reports/surface_legacy_provenance_report.md`.
- `S02` **SURFACE grid** (exploratory_adaptive_shift_grid, high): Exploratory SURFACE fits across six trait sets, including residual PCA and residual pPCA branches. Evidence: `outputs/reports/surface_grid_summary.md`. Artifacts: `scripts/11d_run_surface_grid_job.R; scripts/11e_run_surface_grid_controller.py; outputs/models/surface_grid/`.
- `S03` **SURFACE biological annotation** (exploratory_result_annotation, high): Annotated SURFACE shifts/regimes against locomotor and environment hypotheses for cautious manuscript context. Evidence: `reports/17_surface_shift_manuscript_decision.md; outputs/reports/biological_interpretation_synthesis.md`. Artifacts: `reports/17_surface_shift_manuscript_decision.md; outputs/tables/biological_surface_*`.

### Sensitivity / Robustness
- `D01` **Primary leverage sensitivity** (sensitivity_model_grid, high): Taxon-removal and bipedal-pooling sensitivity branches for the primary residual pPCA locomotor comparison. Evidence: `outputs/reports/primary_branch_leverage_sensitivity_input_preparation.md; outputs/reports/primary_branch_leverage_sensitivity_dashboard.html`. Artifacts: `outputs/tables/primary_branch_leverage_sensitivity_*; outputs/reports/primary_branch_leverage_sensitivity_dashboard.html`.
- `D02` **Primary ASR posterior sensitivity** (posterior_sensitivity_model_grid, high): Compared OUM versus BMS across 100 posterior-sampled collapsed-locomotor ASR regime trees. Evidence: `outputs/reports/primary_branch_asr_posterior_sensitivity_input_preparation.md; outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html`. Artifacts: `scripts/23b_summarize_primary_branch_asr_posterior_sensitivity.R; outputs/reports/primary_branch_asr_posterior_sensitivity_dashboard.html`.
- `D03` **Targeted model adequacy simulations** (simulation_based_model_check, high): Simulation-only adequacy check for baseline and pooled-regime OUM models. Evidence: `outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html`. Artifacts: `scripts/21d_run_primary_branch_targeted_model_adequacy.R; outputs/reports/primary_branch_targeted_model_adequacy_dashboard.html`.
- `D04` **RRphylo rate diagnostics** (rate_heterogeneity_diagnostic, high): Exploratory branch-rate diagnostics highlighting Homo and Neanderthal high-rate leverage. Evidence: `outputs/reports/rrphylo_rate_robustness_dashboard.html`. Artifacts: `outputs/reports/rrphylo_rate_robustness_dashboard.html`.
- `D05` **Rate/diffusion robustness** (comparative_robustness_diagnostic, high): Compared OUwie results with bounded diffusion and phylolm-style diagnostics. Evidence: `outputs/reports/rate_diffusion_robustness_dashboard.html`. Artifacts: `outputs/reports/rate_diffusion_robustness_dashboard.html`.

### Publication Outputs
- `P01` **Primary result synthesis** (manuscript_decision_synthesis, high): Integrated primary OUwie support, sensitivities, rate caution, model adequacy, and SURFACE context into manuscript-safe claims. Evidence: `reports/15_primary_result_interpretation_and_manuscript_decisions.md`. Artifacts: `reports/15_primary_result_interpretation_and_manuscript_decisions.md`.
- `P02` **Publication figure/table build** (publication_artifact_rendering, high): Rendered publication-facing figures, tables, and text snippets from curated outputs. Evidence: `reports/19_publication_figure_table_visual_qa.md; manuscript/figures/; manuscript/tables/`. Artifacts: `scripts/26_build_manuscript_figures_tables_text.R; manuscript/figures/; manuscript/tables/`.
- `P03` **ASR tree figure rendering** (publication_figure_rendering, high): Rendered dense 77-tip environment and locomotor tree figures for main text or supplement use. Evidence: `reports/23_main_text_tree_figure_redesign.md; manuscript/figures/`. Artifacts: `scripts/09u_render_maintext_asr_tree_figures.py; reports/23_main_text_tree_figure_redesign.md`.
- `P04` **Quarto manuscript and supplement** (manuscript_rendering, high): Rendered manuscript and supplement artifacts from Quarto sources and publication figure/table outputs. Evidence: `manuscript/main_text/chapter2_manuscript.qmd; manuscript/supplement/; scripts/18_render_manuscript.R`. Artifacts: `scripts/18_render_manuscript.R; manuscript/main_text/chapter2_manuscript.qmd; manuscript/supplement/`.
- `P05` **Dashboard and visual QA system** (reporting_and_quality_dashboard, high): Aggregated workstream dashboards and publication figure/table QA outputs. Evidence: `outputs/reports/dashboard_index.html; reports/19_publication_figure_table_visual_qa.md; outputs/reports/20_dashboard_system_audit.md`. Artifacts: `scripts/27_update_dashboard_system.py; outputs/reports/dashboard_index.html; reports/19_publication_figure_table_visual_qa.md`.

### Unresolved / Missing
- `R01` **Raw scans/meshes and landmarking source** (missing_or_external_source, low): Laser surface scans and original landmarking environment are scientifically upstream but not present as active redevelopment inputs. Evidence: `data/README.md; outputs/reports/input_file_inventory_report.md; manuscript methods records`. Artifacts: `not staged in CUBOID_CH2_REDEVELOPMENT`.
- `U01` **Dense correspondence / learned morphospace branch not found** (unresolved_absent_branch, medium): No active scripts, mesh artifacts, checkpoints, or outputs were found for dense correspondence, functional maps, common-basis learning, or learned morphospace in CUBOID_CH2_REDEVELOPMENT. Evidence: `recursive file-type inventory; keyword search for dense correspondence, functional maps, mesh formats, checkpoints`. Artifacts: `not found in active redevelopment audit`.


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
