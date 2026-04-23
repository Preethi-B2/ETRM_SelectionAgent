# =============================================================================
# main.py
# ETRM Selection Agent — Orchestrator
#
# Execution order:
#   1. Load all data files
#   2. Parse RTM  (Page 1)
#   3. Run eligibility rules  (Page 2a)
#   4. Run weighted scoring  (Page 2b)
#   5. Shortlist top 3  (Page 2c)
#   6. Run competitor benchmarking  (Page 3)
#   7. Generate report narratives  (Pages 1–4)
#   8. Build PowerPoint  (All pages)
#   9. Print console summary
# =============================================================================
 
import sys
from utils.data_loader import load_etrm_master, load_competitor_data, load_rtm
from utils.logger import logger
from inputs.client_profile import CLIENT_PROFILE
from engine.rtm_parser import RTMParser
from engine.eligibility_engine import EligibilityEngine
from engine.scoring_engine import ScoringEngine
from engine.shortlisting_engine import ShortlistingEngine
from engine.benchmarking_engine import BenchmarkingEngine
from output.report_generator import ReportGenerator
from output.ppt_builder import PPTBuilder
 
 
def main():
    logger.info("=" * 70)
    logger.info("ETRM SELECTION AGENT — START")
    logger.info(f"Client: {CLIENT_PROFILE['company_name']}")
    logger.info("=" * 70)
 
    # ------------------------------------------------------------------
    # STEP 1: Load Data
    # ------------------------------------------------------------------
    try:
        etrm_df       = load_etrm_master()
        competitor_df = load_competitor_data()
        rtm_df        = load_rtm()
    except (FileNotFoundError, ValueError) as e:
        logger.error(f"Data loading failed: {e}")
        sys.exit(1)
 
    # ------------------------------------------------------------------
    # STEP 2: Parse RTM — Page 1
    # ------------------------------------------------------------------
    rtm_parser = RTMParser(rtm_df).parse()
    rtm_summary = rtm_parser.get_page1_summary()
 
    print("\n" + "="*60)
    print("PAGE 1 — REQUIREMENTS SUMMARY")
    print("="*60)
    print(f"Total Requirements: {rtm_summary['total_requirements']}")
    print(f"Priority Distribution: {rtm_summary['priority_distribution']}")
    print(f"Functional Areas: {list(rtm_summary['categories'].keys())}")
    print(f"Critical Requirements:")
    for r in rtm_summary["critical_requirements"]:
        print(f"  [{r['rtm_id']}] {r['requirement']} ({r['functional_area']})")
 
    # ------------------------------------------------------------------
    # STEP 3: Eligibility Rules — Page 2a
    # ------------------------------------------------------------------
    elig_engine = EligibilityEngine(etrm_df, CLIENT_PROFILE).run()
    eligible_df = elig_engine.get_eligible_systems()
    disqualified = elig_engine.get_disqualified_systems()
 
    print("\n" + "="*60)
    print("PAGE 2a — ELIGIBILITY RESULTS")
    print("="*60)
    print(f"Eligible Systems ({len(eligible_df)}): {list(eligible_df['system_name'])}")
    if disqualified:
        print(f"Disqualified Systems ({len(disqualified)}):")
        for d in disqualified:
            print(f"  ✗ {d['system_name']}: {d['reason']}")
 
    if eligible_df.empty:
        logger.error("No eligible systems remain after eligibility filtering. Exiting.")
        sys.exit(1)
 
    # ------------------------------------------------------------------
    # STEP 4: Weighted Scoring — Page 2b
    # ------------------------------------------------------------------
    scoring_engine = ScoringEngine(
        eligible_df,
        CLIENT_PROFILE,
        dimension_boosts=rtm_parser.dimension_boosts
    ).run()
    scored_systems = scoring_engine.get_scored_systems()
 
    print("\n" + "="*60)
    print("PAGE 2b — SCORING RESULTS")
    print("="*60)
    for s in scored_systems:
        print(f"  {s['system_name']}: {s['final_score']:.2f}/100")
        for dim, expl in s["explanations"].items():
            print(f"    [{dim}] {expl}")
 
    # ------------------------------------------------------------------
    # STEP 5: Shortlisting — Page 2c
    # ------------------------------------------------------------------
    shortlist_engine = ShortlistingEngine(scored_systems).run()
    shortlist = shortlist_engine.get_shortlist()
    warning = shortlist_engine.get_warning()
 
    print("\n" + "="*60)
    print("PAGE 2c — SHORTLIST (TOP 3)")
    print("="*60)
    if warning:
        print(f"⚠️  WARNING: {warning}")
    for s in shortlist:
        print(f"  #{s['rank']} [{s['tier']}] {s['system_name']} — Score: {s['final_score']:.2f}")
 
    # ------------------------------------------------------------------
    # STEP 6: Competitor Benchmarking — Page 3
    # ------------------------------------------------------------------
    bench_engine = BenchmarkingEngine(competitor_df, shortlist, CLIENT_PROFILE).run()
    benchmark_report = bench_engine.get_report()
 
    print("\n" + "="*60)
    print("PAGE 3 — COMPETITOR BENCHMARKING")
    print("="*60)
    for c in benchmark_report["competitors"]:
        print(f"  {c['competitor_name']} → {c['etrm_system']} | "
              f"{c['impl_duration_months']}mo | {c['cost_range_usd']}")
    print("\nWHY SHORTLIST WINS:")
    for w in benchmark_report["why_shortlist_wins"]:
        print(f"  {w['system_name']}:")
        for adv in w["advantages"]:
            print(f"    • {adv}")
 
    # ------------------------------------------------------------------
    # STEP 7: Report Generation — Pages 1–4
    # ------------------------------------------------------------------
    report_gen = ReportGenerator(
        client_profile=CLIENT_PROFILE,
        rtm_summary=rtm_summary,
        shortlist=shortlist,
        disqualified=disqualified,
        benchmark_report=benchmark_report,
    )
    pages = report_gen.generate_all()
 
    print("\n" + "="*60)
    print("PAGE 4 — EXECUTIVE SUMMARY")
    print("="*60)
    p4 = pages["page4"]
    print(p4["overview"])
    print("\nShortlisted Systems:")
    print(p4["shortlist_narrative"])
    print("\nRationale:")
    print(p4["rationale"])
    print("\nRisks & Considerations:")
    for i, r in enumerate(p4["risks"], 1):
        print(f"  {i}. {r}")
 
    # ------------------------------------------------------------------
    # STEP 8: PowerPoint Generation
    # ------------------------------------------------------------------
    ppt = PPTBuilder(pages, CLIENT_PROFILE["company_name"])
    ppt_path = ppt.build()
 
    print("\n" + "="*60)
    print(f"✅ ETRM Selection Report saved to: {ppt_path}")
    print("✅ Audit log saved to: logs/")
    print("="*60)
 
 
if __name__ == "__main__":
    main()