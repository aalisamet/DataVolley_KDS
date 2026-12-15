package dev.openvolley.infrastructure;

import dev.openvolley.application.SimulationStore;
import org.springframework.stereotype.Repository;

import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Repository
public class InMemorySimulationStore implements SimulationStore {
    private final ConcurrentMap<String, RunningMatch> matches = new ConcurrentHashMap<>();

    @Override
    public void save(RunningMatch simulation) {
        matches.put(simulation.match().id(), simulation);
    }

    @Override
    public Optional<RunningMatch> find(String id) {
        return Optional.ofNullable(matches.get(id));
    }
}
