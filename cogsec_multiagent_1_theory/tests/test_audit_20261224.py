"""Regression tests for the 2026-12-24 deep audit findings (Part 1)."""

from __future__ import annotations

import math

import pytest

from consensus import (
    ByzantineConsensus,
    CombinedByzantineConsensus,
    CombinedVote,
    ConfidenceByzantineConsensus,
    ConfidenceVote,
    ConsensusConfig,
    ConsensusResult,
    Vote,
    WeightedByzantineConsensus,
    WeightedVote,
)
from provenance import ProvenanceChain, TaintLabel
from sandbox import Belief, BeliefPartition, BeliefState, SandboxConfig, SandboxManager
from trust import TrustMatrix


class TestConsensusValidation:
    @pytest.mark.parametrize("bad", [-0.1, 1.1, 2.0, float("nan"), float("inf"), True])
    def test_out_of_range_vote_belief_rejected(self, bad) -> None:
        with pytest.raises(ValueError, match="belief"):
            Vote("a", "prop", bad)
        with pytest.raises(ValueError, match="belief"):
            WeightedVote("a", "prop", bad)
        with pytest.raises(ValueError, match="belief"):
            ConfidenceVote("a", "prop", bad)
        with pytest.raises(ValueError, match="belief"):
            CombinedVote("a", "prop", bad)

    def test_invalid_config_rejected(self) -> None:
        for kwargs in (
            {"acceptance_threshold": 1.2},
            {"rejection_threshold": -0.1},
            {"acceptance_threshold": 0.2, "rejection_threshold": 0.3},
            {"acceptance_threshold": 0.2, "rejection_threshold": 0.2},
            {"quorum_fraction": 0.0},
            {"quorum_fraction": 1.5},
            {"quorum_fraction": float("nan")},
        ):
            with pytest.raises(ValueError):
                ConsensusConfig(**kwargs)

    def test_high_belief_cannot_manufacture_acceptance(self) -> None:
        consensus = ByzantineConsensus(n_agents=4)
        for i in range(3):
            with pytest.raises(ValueError):
                consensus.submit_vote(Vote(f"a{i}", "prop", belief=2.0))
        consensus.submit_vote(Vote("a3", "prop", belief=0.5))
        result, _ = consensus.compute_consensus("prop")
        assert result == ConsensusResult.UNDECIDED
        assert not consensus.is_decided("prop")

    def test_vote_replacement_clears_decision(self) -> None:
        consensus = ByzantineConsensus(n_agents=4)
        for i in range(3):
            consensus.submit_vote(Vote(f"a{i}", "prop", 0.9))
        consensus.submit_vote(Vote("a3", "prop", 0.5))
        assert consensus.compute_consensus("prop")[0] == ConsensusResult.ACCEPT
        assert consensus.is_decided("prop")
        # Replace two votes with rejecting beliefs: decision must be invalidated.
        consensus.submit_vote(Vote("a0", "prop", 0.0))
        consensus.submit_vote(Vote("a1", "prop", 0.0))
        assert not consensus.is_decided("prop")
        result, _ = consensus.compute_consensus("prop")
        assert result == ConsensusResult.UNDECIDED
        assert not consensus.is_decided("prop")

    def test_weighted_and_confidence_and_combined_invalidate_decision(self) -> None:
        w = WeightedByzantineConsensus(n_agents=4)
        for i in range(3):
            w.submit_vote(WeightedVote(f"a{i}", "prop", 0.9, 1.0))
        assert w.compute_consensus("prop")[0] == ConsensusResult.ACCEPT
        w.submit_vote(WeightedVote("a0", "prop", 0.0, 1.0))
        assert not w.is_decided("prop")

        c = ConfidenceByzantineConsensus(n_agents=4)
        for i in range(3):
            c.submit_vote(ConfidenceVote(f"a{i}", "prop", 0.9, 1.0))
        assert c.compute_consensus("prop")[0] == ConsensusResult.ACCEPT
        c.submit_vote(ConfidenceVote("a0", "prop", 0.0, 1.0))
        assert not c.is_decided("prop")

        k = CombinedByzantineConsensus(n_agents=4)
        for i in range(3):
            k.submit_vote(CombinedVote(f"a{i}", "prop", 0.9, 1.0, 1.0))
        assert k.compute_consensus("prop")[0] == ConsensusResult.ACCEPT
        k.submit_vote(CombinedVote("a0", "prop", 0.0, 1.0, 1.0))
        assert not k.is_decided("prop")


class TestSandboxPartitions:
    def test_duplicate_id_cannot_live_in_both_partitions(self) -> None:
        state = BeliefState()
        state.add_verified(Belief("b1", "verified", 0.9))
        state.add_provisional(Belief("b1", "provisional", 0.4))
        assert "b1" not in state.verified and "b1" in state.provisional
        state.add_verified(Belief("b1", "verified again", 0.9))
        assert "b1" in state.verified and "b1" not in state.provisional

    def test_expiry_reclaims_capacity_and_keeps_verified(self) -> None:
        manager = SandboxManager(SandboxConfig(max_provisional_beliefs=1, default_ttl_seconds=0))
        manager.add_provisional(Belief("p1", "temp", 0.5))
        assert manager.cleanup_expired() == ["p1"]
        assert len(manager.state.provisional) == 0
        # Same id under both partitions: provisional appears then expires, leaving verified intact.
        state_manager = SandboxManager(
            SandboxConfig(max_provisional_beliefs=2, default_ttl_seconds=0)
        )
        state_manager.state.add_verified(Belief("p2", "verified", 0.9))
        state_manager.add_provisional(Belief("p2", "provisional", 0.5))
        assert state_manager.state.get_partition("p2") == BeliefPartition.PROVISIONAL
        expired = state_manager.cleanup_expired()
        assert expired == ["p2"]
        assert "p2" not in state_manager.state.provisional
        manager.add_provisional(Belief("p3", "new", 0.5))


class TestProvenanceValidation:
    def test_duplicate_id_rejected_and_original_preserved(self) -> None:
        chain = ProvenanceChain()
        original = chain.add_belief("b1", "first", TaintLabel.SYSTEM_VERIFIED, "sys")
        with pytest.raises(ValueError, match="already exists"):
            chain.add_belief("b1", "forged", TaintLabel.UNVERIFIED, "attacker")
        stored = chain.get_record("b1")
        assert stored is original and stored.content == "first"

    def test_self_parent_cycle_rejected(self) -> None:
        chain = ProvenanceChain()
        with pytest.raises(ValueError, match="cycle"):
            chain.add_belief("b1", "loop", TaintLabel.AGENT_INTERNAL, "ag", parent_ids=["b1"])


class TestTrustValidation:
    @pytest.mark.parametrize(
        ("outcome", "lr"),
        [
            (-0.1, 0.1),
            (1.1, 0.1),
            (float("nan"), 0.1),
            (float("inf"), 0.1),
            (0.5, -0.1),
            (0.5, 1.1),
            (0.5, float("nan")),
            (0.5, float("inf")),
        ],
    )
    def test_invalid_reputation_inputs_rejected(self, outcome: float, lr: float) -> None:
        matrix = TrustMatrix(n_agents=2)
        before = matrix._reputation[0, 1]
        with pytest.raises(ValueError):
            matrix.update_reputation(0, 1, outcome=outcome, learning_rate=lr)
        assert matrix._reputation[0, 1] == before
        assert math.isfinite(matrix.get_trust(0, 1))
