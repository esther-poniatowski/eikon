"""Messages shared by the commands that render one figure."""

import typer

from eikon.render._handle import FigureHandle

__all__ = ["echo_rendered"]


def echo_rendered(name: str, handle: FigureHandle) -> None:
    """Print the name of a rendered figure and the path of each exported file.

    Parameters
    ----------
    name : str
        Name of the figure.
    handle : FigureHandle
        Handle of the rendered figure.
    """
    if handle.export_paths:
        typer.echo(f"Rendered {name!r}:")
        for fmt_name, path in sorted(handle.export_paths.items()):
            typer.echo(f"  {fmt_name}: {path}")
    else:
        typer.echo(f"Rendered {name!r} (no export formats specified).")
