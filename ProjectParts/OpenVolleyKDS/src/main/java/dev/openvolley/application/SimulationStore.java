package dev.openvolley.application;

import dev.openvolley.domain.Match;

import java.util.Optional;

public interface SimulationStore {
    void save(RunningMatch simulation);
    Optional<RunningMatch> find(String id);

    record RunningMatch(Match match, long startedNanos, int intervalMs) {
        public int visibleRallies(long nowNanos) {
            long elapsed = Math.max(0, nowNanos - startedNanos);
            return (int) Math.min(match.rallies().size(), elapsed / (intervalMs * 1_000_000L));
        }

        public String status(int visible) {
            return visible == match.rallies().size() ? "FINISHED" : "RUNNING";
        }
    }
}
