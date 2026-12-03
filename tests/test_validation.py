import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_identity import validate as identity
from validate_network import validate as network

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def test_network_valid(): assert network(load("network.json")) == []
def test_network_overlap():
    value = load("network.json"); value["networks"]["aws_vpc"] = "10.0.0.0/16"
    assert any("Overlapping" in e for e in network(value))
def test_network_asn_and_backup():
    value = load("network.json"); value["asn"]["azure_vpn"] = 1; value["connectivity"]["backup"] = ""
    assert len(network(value)) >= 2
def test_identity_valid(): assert identity(load("identity.json")) == []
def test_emergency_exclusion():
    value = copy.deepcopy(load("identity.json")); value["policies"][0]["exclude_emergency_accounts"] = False
    assert identity(value)
def test_iam_wildcard():
    value = load("identity.json"); value["iam_policy"]["Statement"][0]["Action"] = "*"
    assert identity(value)
def test_unscoped_write():
    value = load("identity.json"); value["iam_policy"]["Statement"][0]["Action"] = "ec2:TerminateInstances"
    assert identity(value)
