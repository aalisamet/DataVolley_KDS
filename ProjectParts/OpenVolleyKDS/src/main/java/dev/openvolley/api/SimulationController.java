package dev.openvolley.api;

import dev.openvolley.application.SimulationService;
import dev.openvolley.domain.Match;
import dev.openvolley.domain.MatchGenerator;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.net.URI;
import java.time.Instant;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/v1")
public class SimulationController {
    private static final String SOURCE = "SIMULATOR";
    private static final int SCHEMA_VERSION = 1;
    private final SimulationService simulations;

    public SimulationController(SimulationService simulations) {
        this.simulations = simulations;
    }

    @PostMapping("/simulations")
    public ResponseEntity<MatchResponse> create(@RequestBody CreateSimulation request) {
        if (request.scenario() == null || request.rulesetId() == null || request.seed() == null
                || request.intervalMs() == null || request.intervalMs() < 1 || request.intervalMs() > 60_000) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "scenario, rulesetId, seed and intervalMs (1–60000) are required");
        }
        String home = request.homeTeamId() == null ? "MAVI" : request.homeTeamId();
        String away = request.awayTeamId() == null ? "KIRMIZI" : request.awayTeamId();
        var snapshot = simulations.create(home, away, request.scenario(), request.seed(),
                request.intervalMs(), request.rulesetId());
        return ResponseEntity.created(URI.create("/v1/matches/" + snapshot.match().id()))
                .body(metadata(snapshot));
    }

    @GetMapping("/matches/{matchId}")
    public MatchResponse match(@PathVariable String matchId) {
        return metadata(simulations.match(matchId));
    }

    @GetMapping("/matches/{matchId}/rallies")
    public RallyPage rallies(@PathVariable String matchId, @RequestParam(defaultValue = "0") int after,
                             @RequestParam(defaultValue = "50") int limit) {
        if (after < 0 || limit < 1 || limit > 200) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "after must be nonnegative and limit must be 1–200");
        }
        var page = simulations.read(matchId, after, limit);
        var items = page.items().stream().map(rally -> new RallyResponse(
                SCHEMA_VERSION, SOURCE, matchId, matchId + ":" + rally.sequence(), rally.sequence(),
                rally.setNumber(), rally.rallyNumberInSet(), rally.scoreBefore(), rally.scoreAfter(),
                rally.servingTeam(), rally.winnerTeam(), rally.setterPositionBefore(), rally.lineupBefore(),
                null, null, rally.touches())).toList();
        return new RallyPage(items, page.nextAfter(), page.status());
    }

    private MatchResponse metadata(SimulationService.Snapshot snapshot) {
        return new MatchResponse(SCHEMA_VERSION, snapshot.match().id(), SOURCE, snapshot.status(),
                SimulationService.RULESET, "DATAVOLLEY_DEFAULT", snapshot.match().teams(),
                MatchGenerator.COMBINATIONS);
    }

    @ExceptionHandler(SimulationService.MatchNotFound.class)
    public ResponseEntity<Map<String, String>> notFound() {
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(Map.of("message", "Unknown matchId"));
    }

    @ExceptionHandler(SimulationService.UnsupportedSimulation.class)
    public ResponseEntity<Map<String, String>> unsupported(SimulationService.UnsupportedSimulation exception) {
        return ResponseEntity.status(422).body(Map.of("message", exception.getMessage()));
    }

    public record CreateSimulation(String scenario, Long seed, Integer intervalMs, String rulesetId,
                                   String homeTeamId, String awayTeamId) {}

    public record MatchResponse(int schemaVersion, String matchId, String source, String status,
                                String rulesetId, String scoutingProfile, Map<Match.Side, Match.Team> teams,
                                Map<String, Map<String, String>> attackCombinations) {}

    public record RallyPage(List<RallyResponse> items, int nextAfter, String status) {}

    public record RallyResponse(int schemaVersion, String source, String matchId, String rallyId, int sequence,
                                int setNumber, int rallyNumberInSet, Map<Match.Side, Integer> scoreBefore,
                                Map<Match.Side, Integer> scoreAfter, Match.Side servingTeam, Match.Side winnerTeam,
                                Map<Match.Side, Integer> setterPositionBefore,
                                Map<Match.Side, Map<Integer, String>> lineupBefore, Instant startedAt,
                                Instant endedAt, List<Match.Touch> touches) {}
}
