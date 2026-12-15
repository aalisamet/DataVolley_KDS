package dev.openvolley.application;

import dev.openvolley.domain.Match;
import dev.openvolley.domain.MatchGenerator;
import dev.openvolley.domain.TeamCatalog;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.UUID;

import static dev.openvolley.application.SimulationStore.RunningMatch;

@Service
public class SimulationService {
    public static final String RULESET = "INDOOR_DEMO_V1";
    private final SimulationStore store;
    private final MatchGenerator generator = new MatchGenerator();

    public SimulationService(SimulationStore store) {
        this.store = store;
    }

    public Snapshot create(String homeId, String awayId, String scenarioId, long seed, int interval, String ruleset) {
        if (!RULESET.equals(ruleset)) {
            throw new UnsupportedSimulation("Unsupported rulesetId");
        }
        Match.Scenario scenario;
        try {
            scenario = Match.Scenario.valueOf(scenarioId);
        } catch (IllegalArgumentException ex) {
            throw new UnsupportedSimulation("Unsupported scenario");
        }
        var home = TeamCatalog.find(homeId);
        var away = TeamCatalog.find(awayId);
        if (home == null || away == null || homeId.equals(awayId)) {
            throw new UnsupportedSimulation("Choose two distinct teams from MAVI, KIRMIZI, YESIL");
        }
        String id = UUID.randomUUID().toString();
        var match = generator.generate(id, home, away, scenario, seed);
        store.save(new RunningMatch(match, System.nanoTime(), interval));
        return new Snapshot(match, "RUNNING");
    }

    public Snapshot match(String id) {
        var simulation = find(id);
        int visible = simulation.visibleRallies(System.nanoTime());
        return new Snapshot(simulation.match(), simulation.status(visible));
    }

    public Page read(String id, int after, int limit) {
        var simulation = find(id);
        int visible = simulation.visibleRallies(System.nanoTime());
        int start = Math.min(after, visible);
        int end = Math.min(start + limit, visible);
        var items = simulation.match().rallies().subList(start, end);
        return new Page(items, items.isEmpty() ? after : end, simulation.status(visible));
    }

    private RunningMatch find(String id) {
        return store.find(id).orElseThrow(MatchNotFound::new);
    }

    public record Snapshot(Match match, String status) {}
    public record Page(List<Match.Rally> items, int nextAfter, String status) {}

    public static final class MatchNotFound extends RuntimeException {}
    public static final class UnsupportedSimulation extends RuntimeException {
        public UnsupportedSimulation(String message) {
            super(message);
        }
    }
}
