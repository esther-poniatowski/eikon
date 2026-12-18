"""Declarative figure specifications.

Provides dataclasses for defining figures, panels, and data bindings,
plus a parser for constructing specifications from YAML dictionaries.
"""

from eikon.spec._data import DataBinding
from eikon.spec._figure import FigureSpec, SharedLegendConfig, TitleConfig
from eikon.spec._margin_labels import MarginLabelSpec, MarginLabelStyle, MarginTarget
from eikon.spec._override import merge_spec_override
from eikon.spec._panel import PanelSpec
from eikon.spec._parse import parse_figure_file, parse_figure_spec, parse_layout_spec

# The subpackage and the package `eikon` publish the same names.
# pylint: disable=duplicate-code
__all__ = [
    "DataBinding",
    "FigureSpec",
    "MarginLabelSpec",
    "MarginLabelStyle",
    "MarginTarget",
    "PanelSpec",
    "SharedLegendConfig",
    "TitleConfig",
    "merge_spec_override",
    "parse_figure_file",
    "parse_figure_spec",
    "parse_layout_spec",
]
# pylint: enable=duplicate-code
