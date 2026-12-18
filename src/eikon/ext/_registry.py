"""Explicit extension registry and runtime bootstrap helpers."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from eikon.exceptions import RenderError, UnknownPlotTypeError
from eikon.ext._discovery import discover_plugins

__all__ = [
    "ExtensionRegistry",
    "build_runtime_registry",
    "get_default_registry",
]


class ExtensionRegistry:
    """Container for plot types, hooks, and transforms."""

    def __init__(
        self,
        *,
        plot_types: dict[str, Callable[..., None]] | None = None,
        hooks: dict[Any, list[Callable[..., Any]]] | None = None,
        transforms: dict[str, Callable[[Any], Any]] | None = None,
    ) -> None:
        self.plot_types = dict(plot_types or {})
        self.hooks = {hook: list(callbacks) for hook, callbacks in (hooks or {}).items()}
        self.transforms = dict(transforms or {})

    def clone(self) -> "ExtensionRegistry":
        """Return a registry with the same entries, whose later changes leave this one intact."""
        return ExtensionRegistry(
            plot_types=self.plot_types,
            hooks=self.hooks,
            transforms=self.transforms,
        )

    def register_plot_type(self, name: str, fn: Callable[..., None]) -> None:
        self.plot_types[name] = fn

    def get_plot_type(self, name: str) -> Callable[..., None]:
        """Return the plot function registered under a name.

        Raises
        ------
        UnknownPlotTypeError
            If no plot type is registered under *name*.
        """
        fn = self.plot_types.get(name)
        if fn is None:
            raise UnknownPlotTypeError(name, list(self.plot_types.keys()))
        return fn

    def list_plot_types(self) -> list[str]:
        return sorted(self.plot_types.keys())

    def clear_plot_types(self) -> None:
        self.plot_types.clear()

    def register_hook(self, hook: Any, fn: Callable[..., Any]) -> None:
        self.hooks.setdefault(hook, []).append(fn)

    def fire_hook(self, hook: Any, **kwargs: Any) -> None:
        """Call each callback of a hook with the given keywords, in the order of registration."""
        for fn in self.hooks.get(hook, []):
            fn(**kwargs)

    def clear_hooks(self) -> None:
        """Remove the callbacks of every hook and keep the hooks themselves."""
        for hook in list(self.hooks):
            self.hooks[hook] = []

    def register_transform(self, name: str, fn: Callable[[Any], Any]) -> None:
        self.transforms[name] = fn

    def list_transforms(self) -> list[str]:
        return sorted(self.transforms.keys())

    def clear_transforms(self) -> None:
        self.transforms.clear()

    def apply_transforms(self, data: Any, names: tuple[str, ...]) -> Any:
        """Pass the data through the named transforms, in the order of the names.

        Parameters
        ----------
        data : Any
            Data object given to the first transform.
        names : tuple[str, ...]
            Names of the registered transforms.

        Returns
        -------
        Any
            Result of the last transform, or *data* itself when no name is given.

        Raises
        ------
        RenderError
            If a name is not registered.
        """
        result = data
        for name in names:
            fn = self.transforms.get(name)
            if fn is None:
                raise RenderError(f"Unknown data transform: {name!r}")
            result = fn(result)
        return result


_DEFAULT_REGISTRY = ExtensionRegistry()
_BOOTSTRAPPED = False


def get_default_registry() -> ExtensionRegistry:
    """Return the mutable process-local default registry."""
    return _DEFAULT_REGISTRY


def build_runtime_registry() -> ExtensionRegistry:
    """Return a bootstrapped snapshot for one render/runtime session."""
    _bootstrap_default_registry()
    return _DEFAULT_REGISTRY.clone()


def _bootstrap_default_registry() -> None:
    """Register the built-in plot types and the plugins, once in the life of the process."""
    global _BOOTSTRAPPED  # pylint: disable=global-statement  # One flag for the process.
    if _BOOTSTRAPPED:
        return
    # The import registers the plot types, and `eikon.contrib` itself imports this module.
    # pylint: disable-next=import-outside-toplevel,unused-import,cyclic-import
    import eikon.contrib  # noqa: F401

    discover_plugins()
    _BOOTSTRAPPED = True
