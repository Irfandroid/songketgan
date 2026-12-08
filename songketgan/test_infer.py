import torch

from infer import parse_seeds, z_for_seed


def test_z_for_seed_is_deterministic():
    a = z_for_seed(42, 512)
    b = z_for_seed(42, 512)
    assert a.shape == (1, 512)
    assert torch.equal(a, b)


def test_z_for_seed_changes_with_seed():
    assert not torch.equal(z_for_seed(42, 512), z_for_seed(43, 512))


def test_parse_seeds():
    assert parse_seeds("42, 777") == [42, 777]
