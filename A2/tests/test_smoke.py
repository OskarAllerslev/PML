import numpy as np

import pml_a2


def test_package_imports() -> None:
    assert hasattr(pml_a2, "main")
    assert np.allclose(np.ones(3).sum(), 3.0)
