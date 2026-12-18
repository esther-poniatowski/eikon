"""Override and merge logic for figure specifications.

Provides utilities to apply partial overrides to :class:`FigureSpec`
instances, producing new immutable specs with the overrides applied.
"""

from dataclasses import asdict, fields, replace
from typing import Any

from eikon.exceptions import SpecError
from eikon.export._config import ExportSpec
from eikon.layout._grid import LayoutSpec
from eikon.spec._figure import FigureSpec
from eikon.spec._parse import (
    _build_export_spec,
    _build_margin_labels,
    _build_panel,
    _build_shared_legend_config,
    _build_title_config,
    parse_layout_spec,
)

__all__ = ["merge_call_overrides", "merge_spec_override"]

_FIGURE_FIELDS = frozenset(item.name for item in fields(FigureSpec))

# The formats are excluded: the argument `formats` of the render functions decides them.
_EXPORT_SETTINGS = (
    frozenset(item.name for item in fields(ExportSpec)) - _FIGURE_FIELDS - {"formats"}
)


def merge_spec_override(
    base: FigureSpec,
    override: dict[str, Any],
) -> FigureSpec:
    """Apply a dictionary of overrides to a figure specification.

    Only fields present in *override* are changed.  Nested dictionaries
    (``layout``, ``export``, ``metadata``, ``margin_labels``) are
    shallow-merged rather than replaced outright; typed dataclass fields
    are re-parsed from raw dicts when provided.

    Parameters
    ----------
    base : FigureSpec
        The base specification.
    override : dict[str, Any]
        Fields to override.

    Returns
    -------
    FigureSpec
        A new specification with overrides applied.
    """
    kwargs: dict[str, Any] = {}

    for key, value in override.items():
        if key == "metadata" and isinstance(value, dict):
            kwargs["metadata"] = {**base.metadata, **value}
        elif key == "layout" and isinstance(value, dict):
            kwargs["layout"] = parse_layout_spec({**_set_fields(base.layout), **value})
        elif key == "export" and isinstance(value, dict):
            kwargs["export"] = _build_export_spec({**_set_fields(base.export), **value})
        elif key == "title_kwargs" and isinstance(value, dict):
            kwargs["title_kwargs"] = _build_title_config(value)
        elif key == "shared_legend" and isinstance(value, dict):
            kwargs["shared_legend"] = _build_shared_legend_config(value)
        elif key == "margin_labels" and isinstance(value, dict):
            raw = {edge: spec for edge, spec in value.items() if isinstance(spec, dict)}
            parsed = {**value, **_build_margin_labels(raw)}
            kwargs["margin_labels"] = {**(base.margin_labels or {}), **parsed}
        elif key == "tags" and isinstance(value, (list, tuple)):
            kwargs["tags"] = tuple(value)
        elif key == "panels" and isinstance(value, (list, tuple)):
            kwargs["panels"] = tuple(_build_panel(p) if isinstance(p, dict) else p for p in value)
        else:
            kwargs[key] = value

    return replace(base, **kwargs)


def merge_call_overrides(
    base: FigureSpec,
    overrides: dict[str, Any],
) -> FigureSpec:
    """Apply the overrides of one render call to a figure specification.

    A key names a field of :class:`FigureSpec`, merged as
    :func:`merge_spec_override` does, or a setting of :class:`ExportSpec`
    other than the formats: ``{"dpi": 600}`` stands for
    ``{"export": {"dpi": 600}}`` and takes precedence over it.

    Parameters
    ----------
    base : FigureSpec
        The specification to render.
    overrides : dict[str, Any]
        Overrides of the call.

    Returns
    -------
    FigureSpec
        A new specification with the overrides applied, or *base* without
        any override.

    Raises
    ------
    SpecError
        If a key names neither a field nor an export setting.
    """
    unknown = sorted(set(overrides) - _FIGURE_FIELDS - _EXPORT_SETTINGS)
    if unknown:
        accepted = ", ".join(sorted(_FIGURE_FIELDS | _EXPORT_SETTINGS))
        raise SpecError(f"Unknown override(s): {', '.join(unknown)}. Expected: {accepted}.")

    spec = base
    figure_overrides = {key: value for key, value in overrides.items() if key in _FIGURE_FIELDS}
    if figure_overrides:
        spec = merge_spec_override(spec, figure_overrides)
    export_settings = {key: value for key, value in overrides.items() if key in _EXPORT_SETTINGS}
    if export_settings:
        spec = merge_spec_override(spec, {"export": export_settings})
    return spec


def _set_fields(spec: LayoutSpec | ExportSpec | None) -> dict[str, Any]:
    """Return the fields that a nested specification sets, without those left at ``None``.

    The parsers convert each field that they receive, and ``None`` marks a field left unset.
    """
    if spec is None:
        return {}
    return {name: value for name, value in asdict(spec).items() if value is not None}
