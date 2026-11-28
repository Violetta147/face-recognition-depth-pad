"""Weight-format interoperability; no benchmark or training evidence."""
import pytest
import torch

from deepface_pad.models import OfficialCDCN, OfficialCDCNWithDepthHead
from deepface_pad.train import load_initial_weights


@pytest.mark.parametrize("wrapped", [False, True])
@pytest.mark.parametrize("with_head", [False, True])
def test_initializer_preserves_backbone_buffers_and_new_head(tmp_path, wrapped, with_head):
    source = OfficialCDCN(theta=0.7)
    weights = source.state_dict()
    path = tmp_path / "weights.pt"
    torch.save({"model": weights} if wrapped else weights, path)
    target = OfficialCDCNWithDepthHead(theta=0.7) if with_head else OfficialCDCN(theta=0.7)
    head_before = {k: v.clone() for k, v in target.head.state_dict().items()} if with_head else {}
    load_initial_weights(target, path, torch.device("cpu"))
    backbone = target.backbone if with_head else target
    assert all(torch.equal(v, backbone.state_dict()[k]) for k, v in weights.items())
    if with_head:
        assert all(torch.equal(v, target.head.state_dict()[k]) for k, v in head_before.items())


@pytest.mark.parametrize("payload", [{}, {"model": {}}, {"epoch": 100}, {"model": {"x": "invalid"}}])
def test_rejects_metadata_instead_of_weights(tmp_path, payload):
    path = tmp_path / "invalid.pt"
    torch.save(payload, path)
    with pytest.raises(ValueError, match="state_dict"):
        load_initial_weights(OfficialCDCN(), path, torch.device("cpu"))


def test_rejects_missing_backbone_tensor(tmp_path):
    weights = OfficialCDCN().state_dict()
    del weights[next(iter(weights))]
    path = tmp_path / "partial.pt"
    torch.save(weights, path)
    with pytest.raises(RuntimeError, match="incompatible init checkpoint"):
        load_initial_weights(OfficialCDCNWithDepthHead(), path, torch.device("cpu"))
