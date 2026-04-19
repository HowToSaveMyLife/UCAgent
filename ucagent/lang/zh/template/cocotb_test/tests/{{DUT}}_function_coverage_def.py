"""{{DUT}} FG/FC/CK coverage model.

This module defines a stable cocotb-native coverage interface. It does not
depend on toffee and should be the only place that defines FG/FC/CK storage
and sampling helpers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


COVERAGE_SPEC: Dict[str, Dict[str, Tuple[str, ...]]] = {
    "FG-API": {
        "FC-RESET-API": (
            "CK-API-RESET-BASIC",
        ),
    },
}


def _strip_brackets(label: str) -> str:
    label = label.strip()
    if label.startswith("<") and label.endswith(">"):
        return label[1:-1]
    return label


@dataclass
class CoverageNode:
    hit: int = 0
    samples: List[Dict[str, Any]] = field(default_factory=list)


class {{DUT}}CoverageModel:
    """FG/FC/CK coverage recorder with stable APIs."""

    def __init__(self, spec: Optional[Dict[str, Dict[str, Tuple[str, ...]]]] = None) -> None:
        self.spec = spec or COVERAGE_SPEC
        self._data: Dict[str, Dict[str, Any]] = {}
        self._ck_to_path: Dict[str, Tuple[str, str]] = {}
        self._build_storage()

    def _build_storage(self) -> None:
        for fg, fc_map in self.spec.items():
            self._data[fg] = {"node": CoverageNode(), "fcs": {}}
            for fc, cks in fc_map.items():
                self._data[fg]["fcs"][fc] = {"node": CoverageNode(), "cks": {}}
                for ck in cks:
                    if ck in self._ck_to_path:
                        raise ValueError(f"Duplicated CK label in spec: {ck}")
                    self._ck_to_path[ck] = (fg, fc)
                    self._data[fg]["fcs"][fc]["cks"][ck] = CoverageNode()

    def _validate_fg(self, fg: str) -> str:
        fg = _strip_brackets(fg)
        if fg not in self._data:
            raise KeyError(f"Unknown FG label: {fg}")
        return fg

    def _validate_fc(self, fg: str, fc: str) -> str:
        fc = _strip_brackets(fc)
        if fc not in self._data[fg]["fcs"]:
            raise KeyError(f"Unknown FC label under {fg}: {fc}")
        return fc

    def _validate_ck(self, fg: str, fc: str, ck: str) -> str:
        ck = _strip_brackets(ck)
        if ck not in self._data[fg]["fcs"][fc]["cks"]:
            raise KeyError(f"Unknown CK label under {fg}/{fc}: {ck}")
        return ck

    def sample(
        self,
        fg: str,
        fc: str,
        ck: str,
        *,
        hit: bool = True,
        info: Optional[Dict[str, Any]] = None,
    ) -> None:
        fg = self._validate_fg(fg)
        fc = self._validate_fc(fg, fc)
        ck = self._validate_ck(fg, fc, ck)
        node = self._data[fg]["fcs"][fc]["cks"][ck]
        if hit:
            node.hit += 1
        node.samples.append(info or {})
        self._data[fg]["node"].hit += int(bool(hit))
        self._data[fg]["node"].samples.append(info or {})
        self._data[fg]["fcs"][fc]["node"].hit += int(bool(hit))
        self._data[fg]["fcs"][fc]["node"].samples.append(info or {})

    def sample_ck(
        self,
        ck: str,
        *,
        hit: bool = True,
        info: Optional[Dict[str, Any]] = None,
    ) -> None:
        ck = _strip_brackets(ck)
        if ck not in self._ck_to_path:
            raise KeyError(f"Unknown CK label: {ck}")
        fg, fc = self._ck_to_path[ck]
        self.sample(fg=fg, fc=fc, ck=ck, hit=hit, info=info)

    def unresolved_cks(self) -> List[str]:
        pending: List[str] = []
        for fg, fg_item in self._data.items():
            for fc, fc_item in fg_item["fcs"].items():
                for ck, ck_node in fc_item["cks"].items():
                    if ck_node.hit == 0:
                        pending.append(f"{fg}/{fc}/{ck}")
        return pending

    def as_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {"FG": {}, "FC": {}, "CK": {}}
        for fg, fg_item in self._data.items():
            result["FG"][fg] = fg_item["node"].hit
            for fc, fc_item in fg_item["fcs"].items():
                result["FC"][f"{fg}/{fc}"] = fc_item["node"].hit
                for ck, ck_node in fc_item["cks"].items():
                    result["CK"][f"{fg}/{fc}/{ck}"] = ck_node.hit
        return result
