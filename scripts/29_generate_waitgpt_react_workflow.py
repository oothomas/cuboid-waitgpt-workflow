#!/usr/bin/env python3
"""Generate a WaitGPT-inspired React workflow explorer.

The app is a static, browser-openable artifact. It reads the existing
WaitGPT audit node/edge CSVs and rewrites them into a React-based diagram that
uses the interaction ideas from the supplied WaitGPT paper: table/artifact
blocks, operation blocks, result blocks, animated runtime glyphs, a code/evidence
panel, replay, and node-level interrogation context.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NODES_CSV = PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_nodes.csv"
EDGES_CSV = PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_nodes_edges.csv"
DIMENSIONS_CSV = PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_dimensions.csv"
OUT_HTML = PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_waitgpt_react.html"
NOTES_MD = PROJECT_ROOT / "docs" / "cuboid_waitgpt_react_rework_notes.md"


STAGE_LABELS = {
    "legacy_staging": "Evidence Staging",
    "morphometrics": "Landmark GM / Trait Construction",
    "asr_behavior": "Behavior Coding / ASR",
    "model_fitting": "Comparative Modeling",
    "surface": "SURFACE Context",
    "diagnostics": "Sensitivity / Robustness",
    "publication": "Publication Outputs",
    "unresolved": "Unresolved / Missing",
}


RUNTIME_NOTES = {
    "V01": ["424 specimen branch validated", "77 terminal taxa checked", "Neanderthal branch present"],
    "G01": ["126 proximal/distal cuboid articular-facet landmarks", "424 specimens"],
    "G02": ["GPA/PCA/pPCA rebuilt", "Modern 424 branch", "Legacy PC correlations checked"],
    "G04": ["Taxon means", "Ordinary PCA and pPCA trait sets", "Procrustes-coordinate tables"],
    "G05": ["Phylogenetic GLS residualization", "Size variable: mean_log_csize", "Residual pPCA PC1-PC4 primary"],
    "B01": ["77 taxa behavior matrix", "Evidence tiers recorded", "Author/literature review flags retained"],
    "A01": ["BayesTraits V4 root-conditioned ASR", "5 chains", "20M iterations for locomotor run"],
    "A02": ["OUwie-ready regime trees", "Environment, collapsed6, split7", "Max-posterior and threshold branches"],
    "A03": ["100 sampled regime sets", "Marginal-node approximation", "Not posterior tree uncertainty"],
    "O02": ["Primary branch", "Residual pPCA PC1-PC4", "Locomotor OUM favored over BMS"],
    "D01": ["Drop Neanderthal", "Drop Homo sapiens", "Pool Biped to Qwr / Kw-Vc"],
    "D02": ["100 sampled ASR branches", "OUM wins 100/100", "Bounded ASR sensitivity"],
    "D03": ["1000 simulations per selected model", "Core adequacy failures: 0", "Homo-pair caution retained"],
    "D04": ["Homo and Neanderthal high-rate tips", "RRphylo exploratory diagnostic"],
    "S03": ["Exploratory context", "Not confirmatory evidence", "Agreement with locomotor labels modest"],
    "P01": ["Manuscript-safe primary claim", "SURFACE exploratory", "Rate leverage caveat retained"],
    "P02": ["Publication figure/table rendering", "Figure numbering variants remain"],
    "U01": ["No active dense branch found", "No mesh/checkpoint artifacts found in active tree"],
}


CODE_EXTENSIONS = {".R", ".r", ".py", ".qmd", ".Rmd", ".sh"}
CODE_PATTERNS = [
    "read.csv",
    "read_csv",
    "read.table",
    "readr::",
    "readr.",
    "readr_",
    "readr",
    "readRDS",
    "read_rds",
    "read.nexus",
    "write.csv",
    "write_csv",
    "write.table",
    "writeLines",
    "write_text",
    "saveRDS",
    "save_rds",
    "ggsave",
    "dir.create",
    "Path(",
    "pd.read_csv",
    ".to_csv",
    "to_csv",
    "open(",
    "subprocess",
    "gpagen",
    "gm.prcomp",
    "procD.pgls",
    "phyl.pca",
    "OUwie",
    "surface",
    "BayesTraits",
    "rrphylo",
    "quarto",
    "render",
    "manifest",
    "output",
    "outputs/",
    "data/",
    "tree",
    "trait",
    "model",
]


DIMENSION_FIELDS = [
    "node_id",
    "artifact_path",
    "artifact_role",
    "dimension_kind",
    "n_rows",
    "n_cols",
    "n_specimens",
    "n_taxa",
    "n_landmarks",
    "n_coords",
    "n_axes",
    "n_tips",
    "n_states",
    "n_trees",
    "n_jobs",
    "n_models",
    "n_simulations",
    "n_files",
    "dimension_label",
    "evidence_file",
    "confidence",
    "notes",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def split_artifact_paths(value: str) -> list[str]:
    paths: list[str] = []
    for part in (value or "").split(";"):
        cleaned = part.strip()
        if not cleaned or "*" in cleaned:
            continue
        paths.append(cleaned)
    return paths


def resolve_project_path(path_text: str) -> Path | None:
    if path_text.startswith("/"):
        candidate = Path(path_text)
    else:
        candidate = (PROJECT_ROOT / path_text).resolve()
    if candidate.exists() and candidate.is_file():
        return candidate
    return None


def code_language(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".py":
        return "python"
    if suffix in {".r", ".rmd", ".qmd"}:
        return "r"
    if suffix == ".sh":
        return "shell"
    return "text"


def label_words(node: dict[str, str]) -> set[str]:
    raw = f"{node['label']} {node['inferred_kind']} {node['stage']}".replace("/", " ")
    return {word.lower() for word in raw.replace("_", " ").replace("-", " ").split() if len(word) >= 5}


def scored_code_lines(path: Path, node: dict[str, str]) -> list[tuple[int, int]]:
    words = label_words(node)
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    scored: list[tuple[int, int]] = []
    patterns = [pattern.lower() for pattern in CODE_PATTERNS]
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        lower = stripped.lower()
        score = 0
        score += 3 * sum(1 for pattern in patterns if pattern in lower)
        score += sum(1 for word in words if word in lower)
        if index < 35 and (stripped.startswith("#") or stripped.startswith('"""') or lower.startswith("library(") or lower.startswith("import ")):
            score += 1
        if score > 0:
            scored.append((score, index))
    return sorted(scored, key=lambda item: (-item[0], item[1]))


def extract_snippet(path: Path, node: dict[str, str], max_windows: int = 2) -> str:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    scored = scored_code_lines(path, node)
    windows: list[tuple[int, int]] = []
    for _score, index in scored:
        start = max(0, index - 3)
        end = min(len(lines), index + 5)
        if any(not (end < old_start or start > old_end) for old_start, old_end in windows):
            continue
        windows.append((start, end))
        if len(windows) >= max_windows:
            break
    if not windows:
        non_empty = [index for index, line in enumerate(lines) if line.strip()]
        if not non_empty:
            return ""
        start = non_empty[0]
        windows.append((start, min(len(lines), start + 16)))
    snippet_lines: list[str] = []
    for window_index, (start, end) in enumerate(windows):
        if window_index:
            snippet_lines.append("...")
        for line_no in range(start, end):
            line = lines[line_no].rstrip()
            if len(line) > 160:
                line = line[:157] + "..."
            snippet_lines.append(f"{line_no + 1:>4}: {line}")
    return "\n".join(snippet_lines)


def build_code_snippets(nodes: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    snippets: dict[str, list[dict[str, str]]] = {}
    for node in nodes:
        node_snippets: list[dict[str, str]] = []
        for path_text in split_artifact_paths(node.get("file_or_artifact_path", "")):
            path = resolve_project_path(path_text)
            if not path or path.suffix not in CODE_EXTENSIONS:
                continue
            snippet = extract_snippet(path, node)
            if not snippet:
                continue
            try:
                display_path = str(path.relative_to(PROJECT_ROOT))
            except ValueError:
                display_path = str(path)
            node_snippets.append(
                {
                    "path": display_path,
                    "language": code_language(path),
                    "snippet": snippet,
                    "note": "Short static excerpt selected from likely input/output, model, or rendering lines; not executed by this viewer.",
                }
            )
            if len(node_snippets) >= 2:
                break
        if node_snippets:
            snippets[node["node_id"]] = node_snippets
    return snippets


def csv_summary(path_text: str) -> dict[str, int | str] | None:
    path = resolve_project_path(path_text)
    if not path:
        return None
    try:
        with path.open(newline="", encoding="utf-8", errors="replace") as handle:
            reader = csv.reader(handle)
            header = next(reader, [])
            n_rows = sum(1 for _ in reader)
    except OSError:
        return None
    pc_prefixes = ("PC", "pPC", "rPC", "rpPC", "Axis")
    n_axes = sum(1 for col in header if col.startswith(pc_prefixes))
    n_coords = sum(1 for col in header if col.startswith("coord_"))
    return {
        "n_rows": n_rows,
        "n_cols": len(header),
        "n_axes": n_axes,
        "n_coords": n_coords,
    }


def count_files(path_text: str, pattern: str = "*") -> int | None:
    path = (PROJECT_ROOT / path_text).resolve()
    if not path.exists() or not path.is_dir():
        return None
    return sum(1 for item in path.rglob(pattern) if item.is_file())


def count_dirs(path_text: str, prefix: str) -> int | None:
    path = (PROJECT_ROOT / path_text).resolve()
    if not path.exists() or not path.is_dir():
        return None
    return sum(1 for item in path.iterdir() if item.is_dir() and item.name.startswith(prefix))


def add_dimension(rows: list[dict[str, str]], **kwargs: object) -> None:
    row = {field: "" for field in DIMENSION_FIELDS}
    for key, value in kwargs.items():
        if key in row and value is not None:
            row[key] = str(value)
    rows.append(row)


def add_csv_dimension(
    rows: list[dict[str, str]],
    node_id: str,
    path_text: str,
    artifact_role: str,
    dimension_label: str,
    evidence_file: str,
    confidence: str = "high",
    notes: str = "",
    **extra: object,
) -> None:
    summary = csv_summary(path_text)
    if not summary:
        return
    add_dimension(
        rows,
        node_id=node_id,
        artifact_path=path_text,
        artifact_role=artifact_role,
        dimension_kind="tier2_csv_inspected",
        n_rows=summary["n_rows"],
        n_cols=summary["n_cols"],
        n_axes=extra.pop("n_axes", summary["n_axes"] or ""),
        n_coords=extra.pop("n_coords", summary["n_coords"] or ""),
        dimension_label=dimension_label,
        evidence_file=evidence_file,
        confidence=confidence,
        notes=notes,
        **extra,
    )


def build_dimensions(nodes: list[dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    add_dimension(rows, node_id="I01", artifact_path="outputs/tables/input_file_manifest.csv", artifact_role="output manifest", dimension_kind="tier1_reported", n_files=110, dimension_label="110 candidate legacy files", evidence_file="outputs/reports/input_file_inventory_report.md", confidence="high", notes="Report also states 98 recommended copies.")
    add_dimension(rows, node_id="I02", artifact_path="data/", artifact_role="staged copied inputs", dimension_kind="tier1_reported", n_files=98, dimension_label="98 copied/verified staged inputs", evidence_file="outputs/reports/copied_input_report.md", confidence="high", notes="Small approved text/CSV/tree files; no raw scans.")
    add_dimension(rows, node_id="V01", artifact_path="data/analysis_ready/legacy/PROJECT_1/Cuboid_Study/JHE Cuboid Project 2016/model_data424.csv", artifact_role="validated current branch", dimension_kind="tier1_reported", n_specimens=424, n_taxa=77, dimension_label="424 specimens; 77 taxa", evidence_file="outputs/reports/input_provenance_validation_report.md", confidence="high", notes="Includes Homo_sapiens_neanderthalensis.")
    add_dimension(rows, node_id="V01", artifact_path="legacy 423/76 branch", artifact_role="validated legacy branch", dimension_kind="tier1_reported", n_specimens=423, n_taxa=76, dimension_label="423 specimens; 76 extant taxa", evidence_file="outputs/reports/input_provenance_validation_report.md", confidence="high", notes="Neanderthal absent from this legacy branch.")
    add_dimension(rows, node_id="G01", artifact_path="data/exported_primary/legacy/PROJECT_1/Cuboid_Study/JHE Cuboid Project 2016/424_final_morphologika_species-labels.txt", artifact_role="landmark export", dimension_kind="tier1_reported", n_specimens=424, n_landmarks=126, n_coords=378, dimension_label="424 specimens; 126 3D landmarks", evidence_file="outputs/reports/modern_424_gpa_pca_ppca_report.md", confidence="high", notes="Proximal/distal cuboid articular-facet landmarks/semilandmarks.")
    add_csv_dimension(rows, "G01", "data/exported_primary/legacy/PROJECT_1/Cuboid_Study/JHE Cuboid Project 2016/424_final_data.csv", "specimen metadata input", "424 rows x 5 columns", "data/exported_primary/legacy/PROJECT_1/Cuboid_Study/JHE Cuboid Project 2016/424_final_data.csv", n_specimens=424)
    add_csv_dimension(rows, "G02", "data/processed/modern_424_gpa/modern_424_gpa_coordinates.csv", "GPA coordinate output", "424 specimens x 378 coordinate columns", "data/processed/modern_424_gpa/modern_424_gpa_coordinates.csv", n_specimens=424, n_landmarks=126)
    add_dimension(rows, node_id="G03", artifact_path="legacy ordination saved objects and exported PC tables", artifact_role="legacy ordination branch", dimension_kind="tier1_reported", n_specimens=423, n_taxa=76, n_axes=6, dimension_label="423 specimens; 76 taxa; PC1-PC6 legacy scores", evidence_file="outputs/reports/ordination_shape_input_inventory.md", confidence="high", notes="bgPCA/form-model branch is separate legacy/visualization branch.")
    add_csv_dimension(rows, "G03", "data/analysis_ready/legacy/PROJECT_1/Cuboid_Study/JHE Cuboid Project 2016/model_data424.csv", "legacy exported specimen scores", "424 rows x 10 columns; PC1-PC6", "outputs/reports/ordination_shape_input_inventory.md", n_specimens=424, n_axes=6)
    add_csv_dimension(rows, "G04", "data/analysis_ready/ordination_trait_sets/modern_taxon_mean_procrustes_coordinates_77.csv", "taxon mean coordinate trait table", "77 taxa x 378 coordinate columns", "data/analysis_ready/ordination_trait_sets/modern_taxon_mean_procrustes_coordinates_77.csv", n_taxa=77, n_landmarks=126)
    add_csv_dimension(rows, "G04", "data/analysis_ready/ordination_trait_sets/modern_ordinary_pca_taxon_mean_shape_77.csv", "ordinary PCA trait table", "77 taxa; ordinary PCA axes", "data/analysis_ready/ordination_trait_sets/modern_ordinary_pca_taxon_mean_shape_77.csv", n_taxa=77)
    add_csv_dimension(rows, "G04", "data/analysis_ready/ordination_trait_sets/modern_phylogenetic_pca_taxon_mean_shape_77.csv", "phylogenetic PCA trait table", "77 taxa; pPCA axes", "data/analysis_ready/ordination_trait_sets/modern_phylogenetic_pca_taxon_mean_shape_77.csv", n_taxa=77)
    add_csv_dimension(rows, "G05", "data/analysis_ready/ordination_trait_sets/phylo_size_corrected_residual_coordinates_77.csv", "residual coordinate output", "77 taxa x 378 residual coordinate columns", "outputs/reports/phylo_size_corrected_model_input_preparation.md", n_taxa=77, n_landmarks=126)
    add_csv_dimension(rows, "G05", "data/analysis_ready/ordination_trait_sets/phylo_size_corrected_residual_ppca_taxon_mean_shape_77.csv", "residual pPCA output", "77 taxa; residual pPCA axes", "outputs/reports/phylo_size_corrected_model_input_preparation.md", n_taxa=77)
    add_csv_dimension(rows, "G06", "data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/phylo_size_corrected_residual_ppca/locomotor_collapsed6/max_posterior/ouwie_shape_pc1_pc4_phylo_size_corrected.csv", "primary residual shape OUwie input", "77 taxa x 4 residual pPCA axes + regime", "outputs/reports/phylo_size_corrected_model_input_preparation.md", n_taxa=77, n_axes=4)
    file_count = count_files("data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4")
    add_dimension(rows, node_id="G06", artifact_path="data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/", artifact_role="residual model input bundle", dimension_kind="tier2_file_count", n_files=file_count, dimension_label=f"{file_count} model-input files across residual PCA/pPCA branches" if file_count else "residual model-input files", evidence_file="file count under data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/", confidence="high", notes="Lightweight recursive file count only.")
    add_csv_dimension(rows, "B01", "data/behavior_coding/asr_tip_state_coding_matrix_77.csv", "behavior coding matrix", "77 taxa x 48 coding/evidence columns", "data/behavior_coding/asr_tip_state_coding_matrix_77.csv", n_taxa=77)
    add_csv_dimension(rows, "B01", "data/behavior_coding/asr_tip_state_publication_evidence_matrix_77.csv", "publication evidence matrix", "77 taxa x 17 evidence columns", "data/behavior_coding/asr_tip_state_publication_evidence_matrix_77.csv", n_taxa=77)
    add_csv_dimension(rows, "B02", "outputs/tables/asr_behavior_state_agreement_audit.csv", "behavior agreement audit table", "77 taxa x 26 agreement-audit columns", "outputs/tables/asr_behavior_state_agreement_audit.csv", n_taxa=77)
    add_dimension(rows, node_id="T01", artifact_path="data/analysis_ready/branch_77_neanderthal/tree_77_consensus.nex", artifact_role="phylogenetic tree", dimension_kind="tier1_reported", n_tips=77, dimension_label="77 terminal taxa", evidence_file="outputs/reports/phylo_size_corrected_model_input_preparation.md", confidence="high", notes="Consensus tree with Homo_sapiens_neanderthalensis.")
    add_dimension(rows, node_id="A01", artifact_path="outputs/tables/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_run_manifest.csv", artifact_role="BayesTraits ASR run", dimension_kind="tier1_reported", n_tips=77, n_states=6, dimension_label="77 tips; collapsed6 locomotor ASR; 5 chains x 20M", evidence_file="outputs/reports/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_diagnostics.md", confidence="high", notes="Split7 branch also reported; table fields do not include n_chains/n_iterations columns.")
    add_csv_dimension(rows, "A01", "outputs/tables/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_node_posterior_means.csv", "ASR node posterior summary", "node posterior mean table", "outputs/tables/bayestraits_77_root_conditioned_v4_locomotor_20M_5chain_run2_node_posterior_means.csv")
    add_csv_dimension(rows, "A02", "outputs/tables/asr_v4_conditioned_to_regime_branch_manifest.csv", "OUwie regime branch manifest", "ASR-to-OUwie branch manifest", "outputs/tables/asr_v4_conditioned_to_regime_branch_manifest.csv")
    add_csv_dimension(rows, "A03", "outputs/tables/asr_v4_conditioned_posterior_sampled_regime_branch_manifest.csv", "posterior-sampled branch manifest", "300 sampled branch rows; 100 per hypothesis", "outputs/tables/asr_v4_conditioned_posterior_sampled_regime_branch_manifest.csv", n_trees=300)
    add_dimension(rows, node_id="A04", artifact_path="data/analysis_ready/model_branches/asr_77_harmonized/", artifact_role="deterministic graft output", dimension_kind="tier1_reported", n_trees=3, n_tips=77, dimension_label="3 grafted 77-tip regime trees", evidence_file="outputs/reports/asr77_neanderthal_graft_report.md", confidence="high", notes="env.phy77.nex, loc.phy77.nex, l1ou.phy77.nex; no ASR rerun.")
    add_csv_dimension(rows, "O01", "outputs/tables/ouwie_joint_grid_results.csv", "full-form OUwie grid results", "144 successful full-form OUwie jobs", "outputs/reports/ouwie_joint_grid_summary_report.md", n_jobs=144, n_models=144)
    add_csv_dimension(rows, "O02", "outputs/tables/ouwie_size_corrected_shape_grid_results.csv", "residual-shape OUwie grid results", "96 residual-shape OUwie jobs", "outputs/reports/ouwie_size_corrected_shape_grid_summary_report.md", n_jobs=96, n_models=96)
    add_csv_dimension(rows, "O02", "data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/phylo_size_corrected_residual_ppca/locomotor_collapsed6/max_posterior/ouwie_shape_pc1_pc4_phylo_size_corrected.csv", "primary OUwie input table", "77 taxa x 4 residual pPCA axes + regime", "data/analysis_ready/model_branches/phylo_size_corrected_shape_pc1_pc4/phylo_size_corrected_residual_ppca/locomotor_collapsed6/max_posterior/ouwie_shape_pc1_pc4_phylo_size_corrected.csv", n_taxa=77, n_axes=4)
    add_csv_dimension(rows, "O03", "outputs/tables/ouwie_size_corrected_shape_parameter_diagnostics_long.csv", "OUwie parameter diagnostics", "size-corrected shape parameter diagnostics table", "outputs/tables/ouwie_size_corrected_shape_parameter_diagnostics_long.csv")
    add_dimension(rows, node_id="S01", artifact_path="../PROJECT_1/**/surface.save.Rdata", artifact_role="legacy SURFACE modelData77", dimension_kind="tier1_reported", n_rows=77, n_taxa=77, n_axes=5, dimension_label="77 taxa; csize + PC1-PC4", evidence_file="outputs/reports/surface_legacy_provenance_report.md", confidence="high", notes="Reported from saved object; not reloaded by this generator.")
    add_csv_dimension(rows, "S02", "outputs/tables/surface_grid_model_summary.csv", "SURFACE model summary", "6 SURFACE trait-set fits", "outputs/tables/surface_grid_model_summary.csv", n_models=6)
    add_csv_dimension(rows, "S03", "outputs/tables/biological_surface_shift_annotation.csv", "SURFACE shift annotation table", "83 biological SURFACE annotation rows", "outputs/tables/biological_surface_shift_annotation.csv")
    add_csv_dimension(rows, "D01", "outputs/tables/primary_branch_leverage_sensitivity_branch_summary.csv", "leverage sensitivity branch summary", "5 primary/leverage branches", "outputs/tables/primary_branch_leverage_sensitivity_branch_summary.csv")
    asr_job_count = count_files("outputs/tables/primary_branch_asr_posterior_sensitivity_job_results", "*.csv")
    add_dimension(rows, node_id="D02", artifact_path="outputs/tables/primary_branch_asr_posterior_sensitivity_job_results/", artifact_role="ASR posterior sensitivity job outputs", dimension_kind="tier2_file_count", n_files=asr_job_count, n_jobs=asr_job_count, dimension_label=f"{asr_job_count} OUM/BMS job result files across 100 samples" if asr_job_count else "ASR posterior sensitivity job files", evidence_file="file count under outputs/tables/primary_branch_asr_posterior_sensitivity_job_results/", confidence="high", notes="Two fitted model files per sample.")
    add_csv_dimension(rows, "D02", "outputs/tables/primary_branch_asr_posterior_sensitivity_paired_model_comparison.csv", "ASR posterior sensitivity paired comparison", "100 paired OUM/BMS sample comparisons", "outputs/tables/primary_branch_asr_posterior_sensitivity_paired_model_comparison.csv", n_trees=100)
    add_csv_dimension(rows, "D03", "outputs/tables/primary_branch_targeted_adequacy_manifest.csv", "targeted adequacy manifest", "targeted adequacy simulation manifest", "outputs/tables/primary_branch_targeted_adequacy_manifest.csv", n_simulations=1000)
    add_csv_dimension(rows, "D04", "outputs/tables/primary_branch_rrphylo_top_rate_branches.csv", "RRphylo top-rate branches", "top-rate branch table", "outputs/tables/primary_branch_rrphylo_top_rate_branches.csv")
    add_csv_dimension(rows, "D05", "outputs/tables/rate_diffusion_robustness_decision_summary.csv", "rate/diffusion decision summary", "rate/diffusion decision summary table", "outputs/tables/rate_diffusion_robustness_decision_summary.csv")
    manuscript_figs = count_files("manuscript/figures")
    manuscript_tables = count_files("manuscript/tables")
    add_dimension(rows, node_id="P02", artifact_path="manuscript/figures/; manuscript/tables/", artifact_role="publication artifacts", dimension_kind="tier2_file_count", n_files=(manuscript_figs or 0) + (manuscript_tables or 0), dimension_label=f"{manuscript_figs} manuscript figures; {manuscript_tables} manuscript tables/files", evidence_file="file counts under manuscript/figures and manuscript/tables", confidence="high", notes="Lightweight file count; includes duplicate/renumbered figure variants if present.")
    add_dimension(rows, node_id="P05", artifact_path="outputs/reports/; outputs/figures/; outputs/tables/", artifact_role="dashboard/reporting output buckets", dimension_kind="tier2_file_count", n_files=(count_files("outputs/reports") or 0) + (count_files("outputs/figures") or 0) + (count_files("outputs/tables") or 0), dimension_label="dashboard/report/table/figure output buckets counted", evidence_file="lightweight recursive file counts under outputs/reports, outputs/figures, outputs/tables", confidence="medium", notes="Grouped output-bucket count, not a curated publication artifact count.")
    return rows


def write_dimensions_csv(dimensions: list[dict[str, str]]) -> None:
    DIMENSIONS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with DIMENSIONS_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=DIMENSION_FIELDS)
        writer.writeheader()
        writer.writerows(dimensions)


def write_html(nodes: list[dict[str, str]], edges: list[dict[str, str]], dimensions: list[dict[str, str]]) -> None:
    data = {
        "nodes": nodes,
        "edges": edges,
        "dimensions": dimensions,
        "stageLabels": STAGE_LABELS,
        "runtimeNotes": RUNTIME_NOTES,
        "codeSnippets": build_code_snippets(nodes),
        "sourceFiles": {
            "nodes": str(NODES_CSV.relative_to(PROJECT_ROOT)),
            "edges": str(EDGES_CSV.relative_to(PROJECT_ROOT)),
            "dimensions": str(DIMENSIONS_CSV.relative_to(PROJECT_ROOT)),
            "paper": "/Users/oshanethomas/Downloads/2408.01703v1.pdf",
        },
    }
    template = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cuboid WaitGPT-Style Workflow Explorer</title>
  <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
  <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
  <style>
    :root {
      --bg: #f7f6f2;
      --panel: #fffdf8;
      --ink: #262421;
      --muted: #69645c;
      --line: #cfc8bd;
      --artifact: #fff1b8;
      --operation: #ffd7d2;
      --result: #ffffff;
      --checkpoint: #dff0ff;
      --unresolved: #ffe1e5;
      --accent: #ed8b3a;
      --green: #6dbb75;
      --blue: #5ba7c9;
      --shadow: 0 10px 24px rgba(66, 55, 38, 0.12);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      color: var(--ink);
      background: var(--bg);
      font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }
    button, input, select, textarea {
      font: inherit;
      letter-spacing: 0;
    }
    .app {
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr;
    }
    .topbar {
      background: #fffaf0;
      border-bottom: 1px solid var(--line);
      padding: 14px 18px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 16px;
      align-items: center;
    }
    .titleBlock h1 {
      margin: 0;
      font-size: 20px;
      line-height: 1.15;
    }
    .titleBlock p {
      margin: 5px 0 0;
      color: var(--muted);
      font-size: 12px;
    }
    .topControls {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      justify-content: flex-end;
    }
    .controlButton, .chipButton {
      border: 1px solid var(--line);
      background: #ffffff;
      color: var(--ink);
      border-radius: 8px;
      padding: 7px 10px;
      cursor: pointer;
      min-height: 34px;
    }
    .controlButton:hover, .chipButton:hover {
      border-color: var(--accent);
    }
    .controlButton.primary {
      background: #2d2a26;
      color: #ffffff;
      border-color: #2d2a26;
    }
    .shell {
      display: grid;
      grid-template-columns: 300px minmax(820px, 1fr) 500px;
      gap: 12px;
      min-height: 0;
      padding: 12px;
    }
    .shell.detailCollapsed {
      grid-template-columns: 300px minmax(820px, 1fr) 54px;
    }
    .rail, .detail, .diagramWrap {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      min-height: 0;
      overflow: hidden;
    }
    .rail, .detail {
      display: flex;
      flex-direction: column;
    }
    .detail.collapsed {
      background: #fff7e7;
      align-items: stretch;
      justify-content: stretch;
    }
    .detail.collapsed .detailTitle {
      writing-mode: vertical-rl;
      transform: rotate(180deg);
      height: 100%;
      width: 100%;
      border-bottom: 0;
      padding: 14px 0;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
    }
    .detail.collapsed .detailBody {
      display: none;
    }
    .railBody, .detailBody {
      padding: 12px;
      overflow: auto;
    }
    .railTitle, .detailTitle {
      padding: 11px 12px;
      border-bottom: 1px solid var(--line);
      background: #fff7e7;
      font-weight: 700;
      font-size: 13px;
    }
    .message {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #ffffff;
      padding: 10px;
      margin-bottom: 10px;
      font-size: 12px;
      line-height: 1.4;
    }
    .message.user {
      background: #eef7ff;
      border-color: #b8d7ea;
    }
    .message.agent {
      background: #fff4e7;
      border-color: #f0cda6;
    }
    .sectionLabel {
      color: var(--muted);
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      margin: 14px 0 7px;
    }
    .field {
      display: grid;
      gap: 5px;
      margin-bottom: 9px;
      font-size: 12px;
    }
    .field input, .field select, .field textarea {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #ffffff;
      color: var(--ink);
      padding: 8px;
      min-height: 34px;
    }
    .field textarea {
      resize: vertical;
      min-height: 72px;
    }
    .toggleRow, .stageChips {
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
    }
    .chipButton {
      font-size: 11px;
      padding: 5px 8px;
      min-height: 28px;
    }
    .chipButton.active {
      background: #2d2a26;
      color: #ffffff;
      border-color: #2d2a26;
    }
    .progressBox {
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px;
      background: #ffffff;
      margin-top: 8px;
    }
    .progressBox input {
      width: 100%;
    }
    .diagramWrap {
      display: grid;
      grid-template-rows: auto 1fr;
    }
    .diagramHeader {
      border-bottom: 1px solid var(--line);
      background: #fffaf0;
      padding: 10px 12px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 10px;
      align-items: center;
    }
    .legend {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      font-size: 11px;
      color: var(--muted);
      justify-content: flex-end;
    }
    .legendItem {
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }
    .swatch {
      width: 16px;
      height: 12px;
      border-radius: 3px;
      border: 1px solid #bbb;
    }
    .canvasScroller {
      overflow: auto;
      background: #fdfcf8;
    }
    .canvas {
      position: relative;
      background:
        linear-gradient(90deg, rgba(211, 204, 194, 0.28) 1px, transparent 1px) 0 0 / 40px 40px,
        linear-gradient(rgba(211, 204, 194, 0.22) 1px, transparent 1px) 0 0 / 40px 40px,
        #fffdf8;
    }
    .stageBand {
      position: absolute;
      top: 44px;
      width: 292px;
      border: 1px solid rgba(207, 200, 189, 0.85);
      background: rgba(255, 255, 255, 0.55);
      border-radius: 8px;
    }
    .stageTitle {
      position: absolute;
      top: 14px;
      font-size: 12px;
      font-weight: 800;
      color: #4b463f;
      width: 292px;
      text-align: center;
    }
    .edgeLayer {
      position: absolute;
      inset: 0;
      pointer-events: none;
      overflow: visible;
    }
    .edgePath {
      fill: none;
      stroke: #82786c;
      stroke-width: 2.2;
      opacity: 0.76;
      transition: stroke 160ms ease, stroke-width 160ms ease, opacity 160ms ease, filter 160ms ease;
    }
    .edgePath.medium, .edgePath.low {
      stroke-dasharray: 7 6;
    }
    .edgePath.low {
      stroke: #c65f5f;
      opacity: 0.72;
    }
    .edgePath.muted {
      opacity: 0.14;
      stroke-width: 1.8;
    }
    .edgePath.incoming {
      stroke: #1f86c7;
      stroke-width: 4.4;
      opacity: 1;
      filter: drop-shadow(0 0 4px rgba(31, 134, 199, 0.78));
    }
    .edgePath.outgoing {
      stroke: #d47218;
      stroke-width: 4.4;
      opacity: 1;
      filter: drop-shadow(0 0 4px rgba(212, 114, 24, 0.78));
    }
    .edgePath.selected {
      stroke: #6845d8;
      stroke-width: 5;
      opacity: 1;
      filter: drop-shadow(0 0 5px rgba(104, 69, 216, 0.86));
    }
    .edgeLabel {
      fill: #5d554b;
      font-size: 10px;
      font-weight: 700;
      paint-order: stroke;
      stroke: #fffdf8;
      stroke-width: 4px;
      stroke-linejoin: round;
      opacity: 0;
      pointer-events: none;
    }
    .edgeLabel.selected {
      opacity: 1;
    }
    .edgeLabel.connected {
      opacity: 0.95;
    }
    .edgeLabel.incoming {
      fill: #126b9f;
    }
    .edgeLabel.outgoing {
      fill: #9b4c0f;
    }
    .edgeHit {
      fill: none;
      stroke: transparent;
      stroke-width: 16;
      pointer-events: stroke;
      cursor: pointer;
    }
    .glyph rect {
      fill: #ffffff;
      stroke: var(--green);
      stroke-width: 1;
    }
    .glyph .cell {
      fill: var(--green);
      stroke: none;
      opacity: 0.75;
    }
    .glyph.active rect {
      stroke: #6845d8;
      filter: drop-shadow(0 0 4px rgba(104, 69, 216, 0.42));
    }
    .glyph.active .cell {
      fill: #6845d8;
      opacity: 0.9;
    }
    .nodeBlock {
      position: absolute;
      width: 236px;
      min-height: 110px;
      border: 1.5px solid #a9a198;
      border-radius: 8px;
      padding: 9px;
      text-align: left;
      color: var(--ink);
      box-shadow: 0 4px 14px rgba(45, 42, 38, 0.08);
      cursor: pointer;
      z-index: 2;
      transition: transform 120ms ease, opacity 120ms ease, box-shadow 120ms ease, border 120ms ease;
    }
    .port {
      position: absolute;
      width: 10px;
      height: 10px;
      border-radius: 999px;
      background: #fffdf8;
      border: 2px solid #8f877b;
      top: calc(50% - 5px);
      box-shadow: 0 0 0 2px rgba(255, 253, 248, 0.86);
    }
    .port.in { left: -6px; }
    .port.out { right: -6px; }
    .nodeBlock:hover {
      transform: translateY(-1px);
      box-shadow: var(--shadow);
    }
    .nodeBlock.selected {
      border: 3px solid var(--accent);
      box-shadow: 0 0 0 4px rgba(237, 139, 58, 0.18), var(--shadow);
    }
    .nodeBlock.inputNeighbor {
      border-color: #1f86c7;
      box-shadow: 0 0 0 3px rgba(31, 134, 199, 0.16);
    }
    .nodeBlock.outputNeighbor {
      border-color: #d47218;
      box-shadow: 0 0 0 3px rgba(212, 114, 24, 0.17);
    }
    .nodeBlock.bridgeNeighbor {
      border-color: #6a61bf;
      box-shadow: 0 0 0 3px rgba(106, 97, 191, 0.18);
    }
    .nodeBlock.dim {
      opacity: 0.24;
    }
    .nodeBlock.hidden {
      display: none;
    }
    .nodeBlock.table {
      background: var(--artifact);
    }
    .nodeBlock.operation {
      background: var(--operation);
    }
    .nodeBlock.result {
      background: var(--result);
    }
    .nodeBlock.checkpoint {
      background: var(--checkpoint);
    }
    .nodeBlock.unresolved {
      background: var(--unresolved);
      border-color: #df7b83;
    }
    .nodeMeta {
      display: flex;
      justify-content: space-between;
      gap: 6px;
      align-items: center;
      font-size: 10px;
      color: #635e57;
      margin-bottom: 5px;
      text-transform: uppercase;
      font-weight: 700;
    }
    .nodeTitle {
      font-size: 13px;
      line-height: 1.16;
      font-weight: 800;
      margin-bottom: 6px;
    }
    .nodeParam {
      font-size: 10.5px;
      line-height: 1.28;
      color: #4f4942;
    }
    .nodeParam b {
      color: #25221f;
    }
    .miniMatrix {
      display: grid;
      grid-template-columns: repeat(5, 6px);
      gap: 2px;
      margin-top: 6px;
    }
    .miniMatrix span {
      width: 6px;
      height: 5px;
      background: rgba(109, 187, 117, 0.72);
      border-radius: 1px;
    }
    .thumb {
      display: flex;
      gap: 3px;
      align-items: end;
      height: 18px;
      margin-top: 6px;
    }
    .thumb span {
      display: block;
      width: 8px;
      background: #8ab7d8;
      border-radius: 2px 2px 0 0;
    }
    .dimChips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 7px;
    }
    .dimChip {
      display: inline-flex;
      align-items: center;
      min-height: 18px;
      max-width: 100%;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.68);
      border: 1px solid rgba(151, 143, 131, 0.45);
      color: #4e473d;
      padding: 2px 6px;
      font-size: 9.5px;
      font-weight: 750;
      line-height: 1.15;
    }
    .confidence {
      border-radius: 999px;
      padding: 2px 6px;
      font-size: 10px;
      font-weight: 800;
      background: #f0f0ed;
      color: #35312d;
    }
    .confidence.high { background: #dff3e3; color: #236238; }
    .confidence.medium { background: #fff1c8; color: #7a5315; }
    .confidence.low { background: #ffe0e0; color: #8a2525; }
    .detail h2 {
      font-size: 16px;
      margin: 0 0 6px;
    }
    .detail h3 {
      font-size: 12px;
      text-transform: uppercase;
      margin: 16px 0 7px;
      color: var(--muted);
    }
    .detail p {
      font-size: 12px;
      line-height: 1.45;
      margin: 7px 0;
    }
    .keyValue {
      display: grid;
      grid-template-columns: 96px 1fr;
      gap: 7px;
      padding: 7px 0;
      border-bottom: 1px solid #ebe4da;
      font-size: 12px;
    }
    .keyValue strong {
      color: #5d574e;
    }
    .pillList {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .pill {
      border: 1px solid var(--line);
      background: #ffffff;
      border-radius: 999px;
      padding: 4px 8px;
      font-size: 11px;
      cursor: pointer;
    }
    .pill:hover {
      border-color: var(--accent);
    }
    .dataPanel {
      border: 1px solid #cde0c8;
      background: #f7fff2;
      border-radius: 8px;
      padding: 9px;
      margin-top: 8px;
    }
    .dimensionList {
      display: grid;
      gap: 8px;
    }
    .dimensionCard {
      border: 1px solid #d9d1c5;
      border-radius: 8px;
      background: #ffffff;
      padding: 9px;
    }
    .dimensionCardTitle {
      display: flex;
      justify-content: space-between;
      gap: 8px;
      align-items: start;
      margin-bottom: 7px;
      font-size: 12px;
      font-weight: 800;
    }
    .dimensionFacts {
      display: flex;
      gap: 5px;
      flex-wrap: wrap;
      margin: 6px 0;
    }
    .codePanel {
      border: 1px solid #d5cec2;
      border-radius: 8px;
      background: #272822;
      color: #f8f8f2;
      padding: 10px;
      overflow: auto;
      max-height: 210px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 11px;
      line-height: 1.45;
      white-space: pre-wrap;
    }
    .snippetCard {
      border: 1px solid #d5cec2;
      border-radius: 8px;
      background: #ffffff;
      margin: 8px 0;
      overflow: hidden;
    }
    .snippetHeader {
      background: #f5efe4;
      border-bottom: 1px solid #d5cec2;
      padding: 7px 9px;
      display: flex;
      justify-content: space-between;
      gap: 8px;
      align-items: center;
      color: #4c453b;
      font-size: 11px;
      font-weight: 700;
    }
    .snippetCard pre {
      margin: 0;
      padding: 10px;
      max-height: 260px;
      overflow: auto;
      background: #24251f;
      color: #f7f0dc;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 11px;
      line-height: 1.45;
      white-space: pre;
    }
    .contextBox {
      border: 1px solid #f0c36d;
      background: #fff9e8;
      border-radius: 8px;
      padding: 9px;
      font-size: 12px;
      line-height: 1.4;
    }
    .note {
      color: var(--muted);
      font-size: 11px;
      line-height: 1.35;
    }
    @media (max-width: 1200px) {
      .shell {
        grid-template-columns: 260px minmax(720px, 1fr);
      }
      .shell.detailCollapsed {
        grid-template-columns: 260px minmax(720px, 1fr) 54px;
      }
      .detail {
        grid-column: 1 / -1;
        min-height: 360px;
      }
      .shell.detailCollapsed .detail {
        grid-column: auto;
        min-height: 0;
      }
    }
  </style>
</head>
<body>
  <div id="root"></div>
  <script>
    window.WAITGPT_CUBOID_DATA = __DATA_JSON__;
  </script>
  <script type="text/babel">
    const { useEffect, useMemo, useState } = React;
    const DATA = window.WAITGPT_CUBOID_DATA;
    const STAGE_ORDER = [
      "legacy_staging", "morphometrics", "asr_behavior", "model_fitting",
      "surface", "diagnostics", "publication", "unresolved"
    ];
    const NODE_W = 236;
    const NODE_H = 110;
    const X0 = 58;
    const Y0 = 96;
    const COL_W = 366;
    const ROW_H = 176;
    const MAX_ROWS = Math.max(...STAGE_ORDER.map(stage => DATA.nodes.filter(node => node.stage === stage).length));
    const CANVAS_W = X0 + STAGE_ORDER.length * COL_W + 130;
    const CANVAS_H = Y0 + MAX_ROWS * ROW_H + 190;

    function primitiveKind(node) {
      const kind = node.inferred_kind.toLowerCase();
      if (node.stage === "unresolved" || kind.includes("missing") || kind.includes("unresolved")) return "unresolved";
      if (kind.includes("checkpoint") || kind.includes("diagnostic")) return "checkpoint";
      if (kind.includes("artifact") || kind.includes("archive") || kind.includes("source") || kind.includes("tree") || kind.includes("inputs") || kind.includes("tables")) return "table";
      if (node.stage === "publication" || kind.includes("report") || kind.includes("synthesis") || kind.includes("rendering") || kind.includes("result")) return "result";
      return "operation";
    }

    function primitiveLabel(kind) {
      if (kind === "table") return "artifact";
      if (kind === "operation") return "operation";
      if (kind === "checkpoint") return "checkpoint";
      if (kind === "unresolved") return "unresolved";
      return "result";
    }

    function nodeTypeIcon(kind) {
      if (kind === "table") return "table";
      if (kind === "operation") return "op";
      if (kind === "checkpoint") return "qc";
      if (kind === "unresolved") return "gap";
      return "result";
    }

    function layoutNodes(nodes) {
      const counters = Object.fromEntries(STAGE_ORDER.map(stage => [stage, 0]));
      let order = 0;
      return nodes.map(node => {
        const stageIndex = Math.max(0, STAGE_ORDER.indexOf(node.stage));
        const row = counters[node.stage] || 0;
        counters[node.stage] = row + 1;
        const waitKind = primitiveKind(node);
        return {
          ...node,
          waitKind,
          order: order++,
          x: X0 + stageIndex * COL_W,
          y: Y0 + row * ROW_H
        };
      });
    }

    function edgeGeometry(source, target, index = 0) {
      const sameColumn = Math.abs(source.x - target.x) < 12;
      const lane = ((index % 5) - 2) * 6;
      if (sameColumn) {
        const sx = source.x + NODE_W + 3;
        const sy = source.y + NODE_H / 2;
        const tx = target.x + NODE_W + 3;
        const ty = target.y + NODE_H / 2;
        const jog = source.x + NODE_W + 42 + lane;
        const path = `M ${sx} ${sy} C ${jog} ${sy} ${jog} ${ty} ${tx} ${ty}`;
        return { path, labelX: jog + 3, labelY: (sy + ty) / 2 };
      }
      if (target.x > source.x) {
        const sx = source.x + NODE_W + 3;
        const sy = source.y + NODE_H / 2;
        const tx = target.x - 3;
        const ty = target.y + NODE_H / 2;
        const midX = (sx + tx) / 2 + lane;
        const path = `M ${sx} ${sy} C ${midX} ${sy} ${midX} ${ty} ${tx} ${ty}`;
        return { path, labelX: midX + 3, labelY: (sy + ty) / 2 - 6 };
      }
      const sx = source.x - 3;
      const sy = source.y + NODE_H / 2;
      const tx = target.x + NODE_W + 3;
      const ty = target.y + NODE_H / 2;
      const midX = (sx + tx) / 2 - 46 + lane;
      const path = `M ${sx} ${sy} C ${midX} ${sy} ${midX} ${ty} ${tx} ${ty}`;
      return { path, labelX: midX + 3, labelY: (sy + ty) / 2 - 6 };
    }

    function confidenceClass(value) {
      return `confidence ${value || "medium"}`;
    }

    function matchesFilters(node, search, stageFilter, confidenceFilter) {
      const haystack = [
        node.node_id, node.label, node.inferred_kind, node.stage,
        node.file_or_artifact_path, node.description, node.evidence, node.notes
      ].join(" ").toLowerCase();
      const searchOk = !search.trim() || haystack.includes(search.trim().toLowerCase());
      const stageOk = stageFilter === "all" || node.stage === stageFilter;
      const confidenceOk = confidenceFilter === "all" || node.confidence === confidenceFilter;
      return searchOk && stageOk && confidenceOk;
    }

    function truncate(text, max = 72) {
      if (!text) return "";
      return text.length > max ? `${text.slice(0, max - 1)}...` : text;
    }

    function splitPaths(text) {
      return (text || "").split(";").map(item => item.trim()).filter(Boolean);
    }

    function dimensionFacts(row) {
      const fields = [
        ["rows", "n_rows"],
        ["cols", "n_cols"],
        ["specimens", "n_specimens"],
        ["taxa", "n_taxa"],
        ["landmarks", "n_landmarks"],
        ["coords", "n_coords"],
        ["axes", "n_axes"],
        ["tips", "n_tips"],
        ["states", "n_states"],
        ["trees", "n_trees"],
        ["jobs", "n_jobs"],
        ["models", "n_models"],
        ["sims", "n_simulations"],
        ["files", "n_files"],
      ];
      return fields
        .filter(([, key]) => row[key] !== undefined && row[key] !== null && String(row[key]).trim() !== "")
        .map(([label, key]) => `${row[key]} ${label}`);
    }

    function compactDimensionLabel(row) {
      if (row.dimension_label) return row.dimension_label;
      return dimensionFacts(row).join("; ") || row.artifact_role || row.dimension_kind;
    }

    function MatrixGlyph({ path, delay, active }) {
      return (
        <g className={`glyph ${active ? "active" : ""}`}>
          <animateMotion dur="6.5s" begin={`${delay}s`} repeatCount="indefinite" path={path} />
          <rect x="-12" y="-10" width="24" height="20" rx="4" />
          {Array.from({ length: 9 }).map((_, i) => (
            <rect className="cell" key={i} x={-8 + (i % 3) * 6} y={-6 + Math.floor(i / 3) * 5} width="4" height="3" rx="1" />
          ))}
        </g>
      );
    }

    function NodeBlock({ node, selected, dim, hidden, onSelect, dimensions, showDimensions, relation }) {
      const kind = node.waitKind;
      return (
        <button
          className={`nodeBlock ${kind} ${selected ? "selected" : ""} ${relation || ""} ${dim ? "dim" : ""} ${hidden ? "hidden" : ""}`}
          style={{ left: node.x, top: node.y }}
          onClick={(event) => {
            event.stopPropagation();
            onSelect(node.node_id);
          }}
          title={`${node.node_id}: ${node.label}`}
        >
          <span className="port in" aria-hidden="true"></span>
          <span className="port out" aria-hidden="true"></span>
          <div className="nodeMeta">
            <span>{node.node_id} | {nodeTypeIcon(kind)}</span>
            <span className={confidenceClass(node.confidence)}>{node.confidence}</span>
          </div>
          <div className="nodeTitle">{node.label}</div>
          <div className="nodeParam"><b>type</b> {primitiveLabel(kind)}</div>
          <div className="nodeParam"><b>stage</b> {DATA.stageLabels[node.stage] || node.stage}</div>
          {kind === "table" && <div className="miniMatrix">{Array.from({ length: 15 }).map((_, i) => <span key={i}></span>)}</div>}
          {(kind === "result" || kind === "checkpoint") && <div className="thumb">{[10, 16, 8, 20, 13].map((h, i) => <span key={i} style={{ height: h }}></span>)}</div>}
          {showDimensions && dimensions.length > 0 && (
            <div className="dimChips">
              {dimensions.slice(0, 3).map((row, index) => (
                <span className="dimChip" key={`${node.node_id}-dim-${index}`}>{truncate(compactDimensionLabel(row), 34)}</span>
              ))}
            </div>
          )}
        </button>
      );
    }

    function DetailPanel({ node, edgesIn, edgesOut, allNodesById, selectedEdge, setSelectedId, dimensions, dimensionsByNode }) {
      const [prompt, setPrompt] = useState("");
      useEffect(() => {
        if (node) setPrompt(`What evidence supports ${node.node_id}: ${node.label}?`);
      }, [node?.node_id]);
      if (!node) {
        return <div className="detailBody">Select a node or edge.</div>;
      }
      const runtime = DATA.runtimeNotes[node.node_id] || ["No explicit runtime/QC summary was encoded for this node.", "Use the evidence path to inspect the underlying report or script."];
      const edge = selectedEdge;
      const snippets = DATA.codeSnippets[node.node_id] || [];
      const edgeSourceDims = edge ? (dimensionsByNode[edge.source_id] || []) : [];
      const edgeTargetDims = edge ? (dimensionsByNode[edge.target_id] || []) : [];
      return (
        <div className="detailBody">
          <h2>{node.label}</h2>
          <div className="pillList">
            <span className="pill">{node.node_id}</span>
            <span className="pill">{primitiveLabel(node.waitKind)}</span>
            <span className="pill">{node.confidence}</span>
          </div>
          <p>{node.description}</p>
          <div className="keyValue"><strong>Stage</strong><span>{DATA.stageLabels[node.stage] || node.stage}</span></div>
          <div className="keyValue"><strong>Kind</strong><span>{node.inferred_kind}</span></div>
          <div className="keyValue"><strong>Artifacts</strong><span>{node.file_or_artifact_path}</span></div>
          <div className="keyValue"><strong>Evidence</strong><span>{node.evidence}</span></div>
          <div className="keyValue"><strong>Notes</strong><span>{node.notes}</span></div>

          <h3>Intermediate State / QC</h3>
          <div className="dataPanel">
            {runtime.map((item, index) => <p key={index}>{item}</p>)}
          </div>

          <h3>Data Dimensions</h3>
          {dimensions.length ? (
            <div className="dimensionList">
              {dimensions.map((row, index) => (
                <div className="dimensionCard" key={`${node.node_id}-dimension-${index}`}>
                  <div className="dimensionCardTitle">
                    <span>{row.dimension_label || row.artifact_role || "dimension record"}</span>
                    <span className={confidenceClass(row.confidence)}>{row.confidence}</span>
                  </div>
                  <div className="dimensionFacts">
                    {dimensionFacts(row).map(fact => <span className="dimChip" key={fact}>{fact}</span>)}
                  </div>
                  <p><b>Role:</b> {row.artifact_role || "not specified"}</p>
                  <p><b>Artifact:</b> {row.artifact_path || "not specified"}</p>
                  <p><b>Evidence:</b> {row.evidence_file || "not specified"}</p>
                  <p className="note">{row.dimension_kind}. {row.notes}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="contextBox">
              <b>No dimension record yet.</b>
              <p>This node has not been assigned a Tier 1 documented dimension or Tier 2 lightweight file/CSV dimension.</p>
            </div>
          )}

          <h3>Incoming</h3>
          <div className="pillList">
            {edgesIn.length ? edgesIn.map(e => (
              <button className="pill" key={`${e.source_id}-${e.target_id}-${e.relationship_label}`} onClick={() => setSelectedId(e.source_id)}>
                {e.source_id} -> {e.relationship_label}
              </button>
            )) : <span className="note">No upstream edge in this graph.</span>}
          </div>

          <h3>Outgoing</h3>
          <div className="pillList">
            {edgesOut.length ? edgesOut.map(e => (
              <button className="pill" key={`${e.source_id}-${e.target_id}-${e.relationship_label}`} onClick={() => setSelectedId(e.target_id)}>
                {e.relationship_label} -> {e.target_id}
              </button>
            )) : <span className="note">No downstream edge in this graph.</span>}
          </div>

          {edge && (
            <>
              <h3>Selected Edge</h3>
              <div className="contextBox">
                <b>{edge.source_id} -> {edge.target_id}</b>
                <p>{edge.relationship_label}</p>
                <p><b>Evidence:</b> {edge.evidence_file}</p>
                <p><b>Reason:</b> {edge.evidence_snippet_or_reason}</p>
                <p><b>Source dimensions:</b></p>
                <div className="dimensionFacts">
                  {edgeSourceDims.length ? edgeSourceDims.slice(0, 3).map((row, index) => <span className="dimChip" key={`source-dim-${index}`}>{truncate(compactDimensionLabel(row), 42)}</span>) : <span className="note">No source dimension record.</span>}
                </div>
                <p><b>Target dimensions:</b></p>
                <div className="dimensionFacts">
                  {edgeTargetDims.length ? edgeTargetDims.slice(0, 3).map((row, index) => <span className="dimChip" key={`target-dim-${index}`}>{truncate(compactDimensionLabel(row), 42)}</span>) : <span className="note">No target dimension record.</span>}
                </div>
              </div>
            </>
          )}

          <h3>Evidence / Code Panel</h3>
          <div className="codePanel">
{`node_id: ${node.node_id}
label: ${node.label}
primitive: ${primitiveLabel(node.waitKind)}
implementation_or_artifact:
${splitPaths(node.file_or_artifact_path).map(path => `  - ${path}`).join("\n") || "  - none recorded"}
evidence:
${splitPaths(node.evidence).map(path => `  - ${path}`).join("\n") || "  - none recorded"}
confidence: ${node.confidence}
notes: ${node.notes}`}
          </div>

          <h3>Implementation Snippets</h3>
          {snippets.length ? snippets.map(snippet => (
            <div className="snippetCard" key={snippet.path}>
              <div className="snippetHeader">
                <span>{snippet.path}</span>
                <span>{snippet.language}</span>
              </div>
              <pre>{snippet.snippet}</pre>
            </div>
          )) : (
            <div className="contextBox">
              <b>No direct script snippet embedded.</b>
              <p>This node is represented by an artifact, report, wildcard output path, or unresolved source rather than a single executable script in the node table.</p>
            </div>
          )}
          <p className="note">Snippets are static excerpts selected from likely IO/model/rendering lines. They are for inspection only and were not executed by this viewer.</p>

          <h3>Interrogate This Node</h3>
          <div className="field">
            <textarea value={prompt} onChange={event => setPrompt(event.target.value)} />
          </div>
          <div className="contextBox">
            <b>Context package for a follow-up prompt</b>
            <p>{prompt}</p>
            <p>Use node {node.node_id}, its evidence files, and its {edgesIn.length} upstream / {edgesOut.length} downstream dependencies. This local view does not rerun analyses or call an LLM.</p>
          </div>
        </div>
      );
    }

    function App() {
      const positionedNodes = useMemo(() => layoutNodes(DATA.nodes), []);
      const nodeById = useMemo(() => Object.fromEntries(positionedNodes.map(node => [node.node_id, node])), [positionedNodes]);
      const [selectedId, setSelectedId] = useState(null);
      const [selectedEdgeKey, setSelectedEdgeKey] = useState("");
      const [search, setSearch] = useState("");
      const [stageFilter, setStageFilter] = useState("all");
      const [confidenceFilter, setConfidenceFilter] = useState("all");
      const [showAll, setShowAll] = useState(true);
      const [step, setStep] = useState(positionedNodes.length - 1);
      const [playing, setPlaying] = useState(false);
      const [glyphs, setGlyphs] = useState(true);
      const [showDimensions, setShowDimensions] = useState(true);

      useEffect(() => {
        if (!playing || showAll) return;
        const id = window.setInterval(() => {
          setStep(prev => prev >= positionedNodes.length - 1 ? 0 : prev + 1);
        }, 850);
        return () => window.clearInterval(id);
      }, [playing, showAll, positionedNodes.length]);

      const selectedNode = selectedId ? nodeById[selectedId] : null;
      const selectedEdge = DATA.edges.find(edge => `${edge.source_id}->${edge.target_id}:${edge.relationship_label}` === selectedEdgeKey);
      const dimensionsByNode = useMemo(() => {
        return DATA.dimensions.reduce((acc, row) => {
          if (!acc[row.node_id]) acc[row.node_id] = [];
          acc[row.node_id].push(row);
          return acc;
        }, {});
      }, []);

      const activeNodeIds = useMemo(() => {
        return new Set(positionedNodes
          .filter(node => matchesFilters(node, search, stageFilter, confidenceFilter))
          .filter(node => showAll || node.order <= step)
          .map(node => node.node_id));
      }, [positionedNodes, search, stageFilter, confidenceFilter, showAll, step]);

      const edgesIn = selectedNode ? DATA.edges.filter(edge => edge.target_id === selectedNode.node_id) : [];
      const edgesOut = selectedNode ? DATA.edges.filter(edge => edge.source_id === selectedNode.node_id) : [];
      const neighborRoles = useMemo(() => {
        if (!selectedNode) return {};
        const roles = {};
        edgesIn.forEach(edge => {
          roles[edge.source_id] = roles[edge.source_id] && roles[edge.source_id] !== "inputNeighbor" ? "bridgeNeighbor" : "inputNeighbor";
        });
        edgesOut.forEach(edge => {
          roles[edge.target_id] = roles[edge.target_id] && roles[edge.target_id] !== "outputNeighbor" ? "bridgeNeighbor" : "outputNeighbor";
        });
        return roles;
      }, [selectedNode, edgesIn, edgesOut]);

      function selectNode(id) {
        setSelectedId(id);
        setSelectedEdgeKey("");
      }

      function selectEdge(edge) {
        setSelectedEdgeKey(`${edge.source_id}->${edge.target_id}:${edge.relationship_label}`);
        setSelectedId(edge.target_id);
      }

      function clearSelection() {
        setSelectedId(null);
        setSelectedEdgeKey("");
      }

      const visibleEdgeData = DATA.edges
        .map((edge, index) => ({ edge, source: nodeById[edge.source_id], target: nodeById[edge.target_id], index }))
        .filter(item => item.source && item.target)
        .filter(item => activeNodeIds.has(item.source.node_id) && activeNodeIds.has(item.target.node_id));

      return (
        <div className="app">
          <header className="topbar">
            <div className="titleBlock">
              <h1>Cuboid Workflow Explorer, WaitGPT-Style</h1>
              <p>Static React artifact generated from the forensic node/edge tables. It uses WaitGPT-inspired primitives without rerunning analyses.</p>
            </div>
            <div className="topControls">
              <button className="controlButton primary" onClick={() => setShowAll(value => !value)}>{showAll ? "Replay mode" : "Show all"}</button>
              <button className="controlButton" onClick={() => setPlaying(value => !value)} disabled={showAll}>{playing ? "Pause" : "Play"}</button>
              <button className="controlButton" onClick={() => setGlyphs(value => !value)}>{glyphs ? "Hide glyphs" : "Show glyphs"}</button>
              <button className="controlButton" onClick={() => setShowDimensions(value => !value)}>{showDimensions ? "Hide dimensions" : "Show dimensions"}</button>
            </div>
          </header>
          <main className={`shell ${selectedNode ? "" : "detailCollapsed"}`}>
            <aside className="rail">
              <div className="railTitle">Conversation Scaffold</div>
              <div className="railBody">
                <div className="message user">
                  <b>User instruction</b>
                  <p>Reconstruct the cuboid full-form analysis workflow from project records and make the dependency process inspectable.</p>
                </div>
                <div className="message agent">
                  <b>Visual abstraction</b>
                  <p>Each block is an inferred artifact, operation, checkpoint, result, or unresolved source. Edges encode dependency evidence and confidence.</p>
                </div>

                <div className="sectionLabel">Search and filters</div>
                <label className="field">Search
                  <input value={search} onChange={event => setSearch(event.target.value)} placeholder="node id, evidence, script, stage" />
                </label>
                <label className="field">Confidence
                  <select value={confidenceFilter} onChange={event => setConfidenceFilter(event.target.value)}>
                    <option value="all">all</option>
                    <option value="high">high</option>
                    <option value="medium">medium</option>
                    <option value="low">low</option>
                  </select>
                </label>
                <div className="sectionLabel">Stage</div>
                <div className="stageChips">
                  <button className={`chipButton ${stageFilter === "all" ? "active" : ""}`} onClick={() => setStageFilter("all")}>all</button>
                  {STAGE_ORDER.map(stage => (
                    <button key={stage} className={`chipButton ${stageFilter === stage ? "active" : ""}`} onClick={() => setStageFilter(stage)}>
                      {DATA.stageLabels[stage]}
                    </button>
                  ))}
                </div>

                <div className="sectionLabel">Generation replay</div>
                <div className="progressBox">
                  <input type="range" min="0" max={positionedNodes.length - 1} value={showAll ? positionedNodes.length - 1 : step} onChange={event => { setShowAll(false); setStep(Number(event.target.value)); }} />
                  <p className="note">Replay approximates the project-forensic discovery order, not the historical execution order.</p>
                </div>

                <div className="sectionLabel">Primitive vocabulary</div>
                <div className="message">
                  <p><b>artifact</b>: data/table-like source or intermediate.</p>
                  <p><b>operation</b>: analysis step inferred from scripts/reports.</p>
                  <p><b>result</b>: report, figure, manuscript, or model-output synthesis.</p>
                  <p><b>checkpoint</b>: QC or diagnostic review point.</p>
                </div>
              </div>
            </aside>

            <section className="diagramWrap">
              <div className="diagramHeader">
                <div>
                  <b>Data-operation chain view</b>
                  <div className="note">Click nodes or edges. Animated matrix glyphs mark data/provenance flowing through active dependencies.</div>
                </div>
                <div className="legend">
                  <span className="legendItem"><span className="swatch" style={{ background: "var(--artifact)" }}></span>artifact</span>
                  <span className="legendItem"><span className="swatch" style={{ background: "var(--operation)" }}></span>operation</span>
                  <span className="legendItem"><span className="swatch" style={{ background: "var(--result)" }}></span>result</span>
                  <span className="legendItem"><span className="swatch" style={{ background: "var(--checkpoint)" }}></span>checkpoint</span>
                  <span className="legendItem"><span className="swatch" style={{ background: "var(--unresolved)" }}></span>unresolved</span>
                </div>
              </div>
              <div className="canvasScroller">
                <div className="canvas" style={{ width: CANVAS_W, height: CANVAS_H }} onClick={clearSelection}>
                  {STAGE_ORDER.map((stage, index) => (
                    <React.Fragment key={stage}>
                      <div className="stageTitle" style={{ left: X0 - 28 + index * COL_W }}>{DATA.stageLabels[stage]}</div>
                      <div className="stageBand" style={{ left: X0 - 28 + index * COL_W, height: CANVAS_H - 124 }}></div>
                    </React.Fragment>
                  ))}
                  <svg className="edgeLayer" width={CANVAS_W} height={CANVAS_H} viewBox={`0 0 ${CANVAS_W} ${CANVAS_H}`}>
                    <defs>
                      <marker id="arrowHead" markerWidth="10" markerHeight="8" refX="8" refY="4" orient="auto">
                        <path d="M 0 0 L 8 4 L 0 8 z" fill="#8f877b" />
                      </marker>
                      <marker id="arrowIncoming" markerWidth="11" markerHeight="9" refX="9" refY="4.5" orient="auto">
                        <path d="M 0 0 L 9 4.5 L 0 9 z" fill="#1f86c7" />
                      </marker>
                      <marker id="arrowOutgoing" markerWidth="11" markerHeight="9" refX="9" refY="4.5" orient="auto">
                        <path d="M 0 0 L 9 4.5 L 0 9 z" fill="#d47218" />
                      </marker>
                      <marker id="arrowSelected" markerWidth="12" markerHeight="10" refX="10" refY="5" orient="auto">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#6845d8" />
                      </marker>
                    </defs>
                    {visibleEdgeData.map(({ edge, source, target, index }) => {
                      const geometry = edgeGeometry(source, target, index);
                      const path = geometry.path;
                      const key = `${edge.source_id}->${edge.target_id}:${edge.relationship_label}`;
                      const selected = selectedEdgeKey === key;
                      const relation = selectedNode
                        ? edge.target_id === selectedNode.node_id
                          ? "incoming"
                          : edge.source_id === selectedNode.node_id
                            ? "outgoing"
                            : ""
                        : "";
                      const connected = relation === "incoming" || relation === "outgoing";
                      const muted = selectedNode && !connected && !selected;
                      const markerId = selected ? "arrowSelected" : relation === "incoming" ? "arrowIncoming" : relation === "outgoing" ? "arrowOutgoing" : "arrowHead";
                      return (
                        <g key={key}>
                          <path className={`edgePath ${edge.confidence} ${relation} ${muted ? "muted" : ""} ${selected ? "selected" : ""}`} d={path} markerEnd={`url(#${markerId})`} />
                          <path
                            className="edgeHit"
                            d={path}
                            onClick={(event) => {
                              event.stopPropagation();
                              selectEdge(edge);
                            }}
                          />
                          <text className={`edgeLabel ${relation} ${connected ? "connected" : ""} ${selected ? "selected" : ""}`} x={geometry.labelX} y={geometry.labelY}>{truncate(edge.relationship_label, 34)}</text>
                          {glyphs && (connected || selected || index % 2 === 0) && <MatrixGlyph path={path} delay={(index % 6) * 0.25} active={connected || selected} />}
                        </g>
                      );
                    })}
                  </svg>
                  {positionedNodes.map(node => {
                    const filterMatch = matchesFilters(node, search, stageFilter, confidenceFilter);
                    const active = showAll || node.order <= step;
                    return (
                      <NodeBlock
                        key={node.node_id}
                        node={node}
                        selected={selectedNode && selectedNode.node_id === node.node_id}
                        hidden={!filterMatch}
                        dim={!active}
                        onSelect={selectNode}
                        dimensions={dimensionsByNode[node.node_id] || []}
                        showDimensions={showDimensions}
                        relation={selectedNode && node.node_id !== selectedNode.node_id ? neighborRoles[node.node_id] : ""}
                      />
                    );
                  })}
                </div>
              </div>
            </section>

            <aside className={`detail ${selectedNode ? "" : "collapsed"}`}>
              <div className="detailTitle">{selectedNode ? "Node Details / Steering Context" : "Details"}</div>
              <DetailPanel
                node={selectedNode}
                edgesIn={edgesIn}
                edgesOut={edgesOut}
                allNodesById={nodeById}
                selectedEdge={selectedEdge}
                setSelectedId={selectNode}
                dimensions={selectedNode ? (dimensionsByNode[selectedNode.node_id] || []) : []}
                dimensionsByNode={dimensionsByNode}
              />
            </aside>
          </main>
        </div>
      );
    }

    ReactDOM.createRoot(document.getElementById("root")).render(<App />);
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(
        template.replace("__DATA_JSON__", json.dumps(data, ensure_ascii=True)),
        encoding="utf-8",
    )


def write_notes(nodes: list[dict[str, str]], edges: list[dict[str, str]], dimensions: list[dict[str, str]]) -> None:
    notes = f"""# WaitGPT-Style React Rework Notes

Date: 2026-06-01

Project root: `{PROJECT_ROOT}`

Source paper supplied by user: `/Users/oshanethomas/Downloads/2408.01703v1.pdf`

Generated artifact: `figures/cuboid_waitgpt_workflow_waitgpt_react.html`

Source graph data:

- `docs/cuboid_waitgpt_workflow_nodes.csv` ({len(nodes)} nodes)
- `docs/cuboid_waitgpt_workflow_nodes_edges.csv` ({len(edges)} edges)
- `docs/cuboid_waitgpt_workflow_dimensions.csv` ({len(dimensions)} dimension records)

## WaitGPT Cues Used

From the supplied WaitGPT paper, this rework borrows these design ideas:

- A graph of table/artifact, operation, and result primitives.
- Operation blocks that prioritize operation type and determinant parameters rather than raw code.
- Links that show input/output dependencies.
- Runtime-state glyphs that move along links.
- A toggle/replay style view for watching the diagram grow.
- A side panel for intermediate data, evidence, and node-level interrogation.
- A code/evidence panel that maps selected visual nodes back to source records.

## Adaptation For This Project

The cuboid project is not a live Pandas session, so the app does not parse or execute code. Instead, it treats the forensic audit node/edge CSVs as the diagram specification. In this adaptation:

- WaitGPT table nodes become data artifacts, trees, staged inputs, saved archives, and model-ready tables.
- WaitGPT operation nodes become inferred analysis stages such as GPA, residualization, ASR, OUwie, SURFACE, sensitivity grids, and rendering.
- WaitGPT result nodes become reports, dashboards, manuscript artifacts, figures, and synthesis records.
- Runtime glyphs represent provenance or analysis state moving through dependencies, not live dataframe rows.
- Node interrogation creates a local context package for follow-up review; it does not call an LLM or modify analysis code.

## UI Rework Applied

- Stage columns now use wider spacing and a taller row pitch so within-column arrows are visible.
- Edges are routed from left/right ports where possible, with selected-edge labels shown on click.
- Selecting a node highlights its incoming dependency arrows in blue and outgoing dependency arrows in amber, while muting unrelated edges.
- Nodes expose visible input/output ports to make dependency direction easier to follow.
- The detail panel embeds static implementation snippets for script-backed nodes. The generator selected excerpts from likely input/output, model, and rendering lines in the source scripts.
- The right detail panel was widened to make code snippets readable.
- The detail panel now collapses to a narrow side tab when no node is selected, and clicking open graph space clears the current node selection.
- Data-dimension chips can be toggled on node cards, and the detail panel now shows Tier 1 documented dimensions plus Tier 2 lightweight CSV/header/file-count dimensions.

## Current Limitations

- The source HTML depends on browser-loaded React and Babel from public CDNs; the portable zip package rewrites these to local vendored files.
- The replay order is the audit-node order, not guaranteed historical execution order.
- The diagram is manually laid out by stage columns; it is not an automatic DAG layout solver, although row spacing and edge routing have been improved.
- Code snippets are static evidence excerpts, not complete script listings or executed code.
- Dimension records are conservative. They do not inspect `.rds` internals or infer unrecorded dimensions from model objects.
- It cannot rerun, refine, or patch analyses from the browser.
- Per-figure source provenance is still incomplete because the underlying project records do not yet provide a full figure/table source map.
"""
    NOTES_MD.write_text(notes, encoding="utf-8")


def main() -> None:
    nodes = read_csv(NODES_CSV)
    edges = read_csv(EDGES_CSV)
    dimensions = build_dimensions(nodes)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    write_dimensions_csv(dimensions)
    write_html(nodes, edges, dimensions)
    write_notes(nodes, edges, dimensions)
    print(f"Wrote {OUT_HTML.relative_to(PROJECT_ROOT)}")
    print(f"Wrote {DIMENSIONS_CSV.relative_to(PROJECT_ROOT)}")
    print(f"Wrote {NOTES_MD.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
