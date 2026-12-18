"""Built-in plot type wrappers for matplotlib and seaborn.

Importing this package registers all built-in plot types in the
extension registry.  Seaborn types are registered eagerly (the
decorator fires on import) but the actual seaborn import is deferred
to first invocation.
"""

# The import itself registers the plot types.
from eikon.contrib import _matplotlib, _seaborn  # noqa: F401  # pylint: disable=unused-import
