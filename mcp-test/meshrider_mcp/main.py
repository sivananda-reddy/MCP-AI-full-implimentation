"""
Main entry point for MeshRider MCP Foundation

This script demonstrates how to use the complete MCP orchestration
for MeshRider automation testing.
"""

import asyncio
import logging
import json
from typing import Dict, Any
import argparse
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meshrider_mcp.core.orchestrator import (
    ClaudeCodeMCPOrchestrator,
    TestConfiguration,
    OrchestrationMode
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('meshrider_mcp.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

async def run_demo():
    """Run a demonstration of the MeshRider MCP Foundation"""
    
    logger.info("Starting MeshRider MCP Foundation Demo")
    
    # Configure the test suite
    config = TestConfiguration(
        mode=OrchestrationMode.MULTI_AI_CONSENSUS,
        ai_models=["gpt4", "gemini", "claude", "copilot"],
        mcp_tools=["playwright", "ssh_meshrider_001", "rf_validation"],
        validation_threshold=0.8,
        max_retries=3,
        timeout=300
    )
    
    # Initialize the orchestrator
    orchestrator = ClaudeCodeMCPOrchestrator(config)
    
    try:
        # Run the complete test suite
        results = await orchestrator.run_complete_test_suite()
        
        # Print results
        print("\n" + "="*80)
        print("MESHRIDER MCP FOUNDATION - TEST RESULTS")
        print("="*80)
        
        # Summary
        summary = results["results"]["summary"]
        print(f"\n�� SUMMARY:")
        print(f"   Total Devices: {len(results['devices'])}")
        print(f"   Total Scenarios: {summary['total_scenarios']}")
        print(f"   Passed: {summary['passed_scenarios']}")
        print(f"   Failed: {summary['failed_scenarios']}")
        print(f"   Success Rate: {summary['success_rate']:.1%}")
        
        # AI Insights
        ai_insights = results["results"]["ai_insights"]
        print(f"\n🤖 AI INSIGHTS:")
        if isinstance(ai_insights, dict):
            for model, insights in ai_insights.items():
                print(f"   {model.upper()}:")
                if isinstance(insights, dict):
                    for key, value in insights.items():
                        if isinstance(value, list):
                            print(f"     {key}: {', '.join(str(v) for v in value[:3])}...")
                        else:
                            print(f"     {key}: {value}")
                else:
                    print(f"     {insights}")
        else:
            print(f"   {ai_insights}")
        
        # Report
        report = results["report"]
        print(f"\n📋 RECOMMENDATIONS:")
        for rec in report["recommendations"][:5]:  # Show first 5
            print(f"   • {rec['title']}: {rec['description']}")
        
        print(f"\n⚠️  RISK ASSESSMENT:")
        print(f"   Overall Risk Level: {report['risk_assessment']['overall_risk_level'].upper()}")
        
        # Save results to file
        with open("meshrider_test_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: meshrider_test_results.json")
        
        # Generate HTML report
        html_report = orchestrator.reporting_engine.export_report(report, "html")
        with open("meshrider_test_report.html", "w") as f:
            f.write(html_report)
        
        print(f"📄 HTML report saved to: meshrider_test_report.html")
        
        logger.info("Demo completed successfully")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        raise

async def run_custom_test(config_file: str):
    """Run a custom test using configuration from file"""
    
    logger.info(f"Running custom test with config: {config_file}")
    
    # Load configuration
    with open(config_file, 'r') as f:
        config_data = json.load(f)
    
    # Create configuration object
    config = TestConfiguration(
        mode=OrchestrationMode(config_data.get("mode", "multi_ai_consensus")),
        ai_models=config_data.get("ai_models", ["gpt4", "gemini"]),
        mcp_tools=config_data.get("mcp_tools", ["playwright"]),
        validation_threshold=config_data.get("validation_threshold", 0.8),
        max_retries=config_data.get("max_retries", 3),
        timeout=config_data.get("timeout", 300)
    )
    
    # Initialize and run
    orchestrator = ClaudeCodeMCPOrchestrator(config)
    results = await orchestrator.run_complete_test_suite()
    
    # Save results
    output_file = config_data.get("output_file", "custom_test_results.json")
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"Custom test completed. Results saved to: {output_file}")

def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(description="MeshRider MCP Foundation")
    parser.add_argument("--demo", action="store_true", help="Run demonstration")
    parser.add_argument("--config", type=str, help="Custom configuration file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    if args.demo:
        asyncio.run(run_demo())
    elif args.config:
        asyncio.run(run_custom_test(args.config))
    else:
        # Default to demo
        asyncio.run(run_demo())

if __name__ == "__main__":
    main()
