"""Tests for check_model.py: the good model passes, each broken variant raises its code.
Run: python3 -m pytest -q archimate/scripts/tests"""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import check_model  # noqa: E402

GOOD = (HERE / "good.xml").read_text()


def codes(tmp_path, xml):
    f = tmp_path / "m.xml"
    f.write_text(xml)
    return {x["code"] for x in check_model.check(f)[0] if x["level"] == "error"}


def add_rel(rel):
    return GOOD.replace("</relationships>", rel + "\n  </relationships>")


def test_good_model_passes(tmp_path):
    assert codes(tmp_path, GOOD) == set()


@pytest.mark.parametrize("rel,code", [
    ('<relationship identifier="id-x" source="id-role" target="id-p3" xsi:type="Specialization"/>', "AM-R03"),
    ('<relationship identifier="id-x" source="id-obj" target="id-p2" xsi:type="Flow"/>', "AM-R04"),
    ('<relationship identifier="id-x" source="id-p2" target="id-out" xsi:type="Triggering"/>', "AM-R04"),
    ('<relationship identifier="id-x" source="id-obj" target="id-p2" xsi:type="Access"/>', "AM-R05"),
    ('<relationship identifier="id-x" source="id-p2" target="id-app" xsi:type="Access"/>', "AM-R05"),
    ('<relationship identifier="id-x" source="id-obj" target="id-p2" xsi:type="Serving"/>', "AM-R06"),
    ('<relationship identifier="id-x" source="id-role" target="id-out" xsi:type="Assignment"/>', "AM-R06"),
    ('<relationship identifier="id-x" source="id-j" target="id-p3" xsi:type="Flow"/>', "AM-J01"),
    ('<relationship identifier="id-x" source="id-role" target="id-ghost" xsi:type="Assignment"/>', "AM-R02"),
    ('<relationship identifier="id-x" source="id-role" target="id-p3" xsi:type="Uses"/>', "AM-R01"),
    ('<relationship identifier="id-r1" source="id-role" target="id-p3" xsi:type="Assignment"/>', "AM-X02"),
])
def test_relationship_rules(tmp_path, rel, code):
    assert code in codes(tmp_path, add_rel(rel))


def test_unknown_type_and_missing_name(tmp_path):
    xml = GOOD.replace('</elements>', '<element identifier="id-y" xsi:type="BusinessWidget"><name>W</name></element>\n'
                                       '<element identifier="id-z" xsi:type="Capability"/>\n  </elements>')
    assert {"AM-E01", "AM-E02"} <= codes(tmp_path, xml)


def test_view_references(tmp_path):
    xml = GOOD.replace('elementRef="id-out"', 'elementRef="id-nowhere"')
    xml = xml.replace('relationshipRef="id-r3"', 'relationshipRef="id-nothing"')
    xml = xml.replace('relationshipRef="id-r8" xsi:type="Relationship" source="n-app" target="n-p1"',
                      'relationshipRef="id-r8" xsi:type="Relationship" source="n-app" target="n-p2"')
    assert {"AM-V01", "AM-V02", "AM-V03"} <= codes(tmp_path, xml)


def test_nesting_without_relationship_warns(tmp_path):
    xml = GOOD.replace('<relationship identifier="id-r10" source="id-role" target="id-p3" xsi:type="Assignment"/>', "")
    f = tmp_path / "n.xml"
    f.write_text(xml)
    assert "AM-V04" in {x["code"] for x in check_model.check(f)[0]}


def test_not_xml(tmp_path):
    assert codes(tmp_path, "<model><oops>") == {"AM-X01"}
