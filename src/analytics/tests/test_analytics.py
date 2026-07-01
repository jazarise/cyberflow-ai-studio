import pytest
from src.analytics.manager import AnalyticsManager

def test_data_ingestion_and_tenant_isolation():
    manager = AnalyticsManager()
    
    manager.collector.collect("tenant_A", "latency", 100.0)
    manager.collector.collect("tenant_A", "latency", 150.0)
    manager.collector.collect("tenant_B", "latency", 500.0)
    
    avg_A = manager.warehouse.aggregate_avg("tenant_A", "latency")
    avg_B = manager.warehouse.aggregate_avg("tenant_B", "latency")
    avg_C = manager.warehouse.aggregate_avg("tenant_C", "latency")
    
    assert avg_A == 125.0
    assert avg_B == 500.0
    assert avg_C == 0.0

def test_anomaly_detection():
    manager = AnalyticsManager()
    
    # Baseline
    manager.collector.collect("tenant_A", "tokens", 100)
    manager.collector.collect("tenant_A", "tokens", 100)
    
    # Spike (200 threshold)
    is_anomaly = manager.anomaly.check_for_anomalies("tenant_A", "tokens", 250)
    assert is_anomaly is True
    
    # Normal (150 is under 2x of 100)
    is_anomaly_normal = manager.anomaly.check_for_anomalies("tenant_A", "tokens", 150)
    assert is_anomaly_normal is False

def test_dashboard_generation():
    manager = AnalyticsManager()
    
    # Seed data
    manager.collector.collect("tenant_A", "llm_tokens", 1000)
    
    # Trigger generation
    payload = manager.get_dashboard("tenant_A", role="executive")
    
    assert payload["title"] == "Executive Overview"
    assert len(payload["kpis"]) == 1
    assert payload["kpis"][0]["name"] == "Avg Token Usage"
    
    assert len(payload["forecasts"]) == 1
    assert payload["forecasts"][0]["metric_name"] == "llm_tokens"
