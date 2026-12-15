package dev.openvolley.domain;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import static dev.openvolley.domain.Match.*;
import static dev.openvolley.domain.Match.Side.*;

public final class MatchGenerator {
    public static final Map<String, Map<String, String>> COMBINATIONS = Map.of(
            "V5", Map.of("description", "4 numara yüksek top"),
            "X1", Map.of("description", "3 numara kısa top"),
            "V6", Map.of("description", "2 numara yüksek top"));
    private static final List<String> FRONT_ROW_CODES = List.of("V6", "X1", "V5");

    public Match generate(String id, Team home, Team away, Scenario scenario, long seed) {
        var random = new Random(seed);
        var rallies = new ArrayList<Rally>();
        int homeSets = 0;
        int awaySets = 0;
        Side openingServer = scenario == Scenario.NORMAL ? HOME : AWAY;
        for (int set = 1; homeSets < 3 && awaySets < 3; set++) {
            var homeLine = new Lineup(home);
            if (scenario == Scenario.P2_SIDEOUT_SLUMP) {
                homeLine.rotate();
                homeLine.rotate();
            }
            var awayLine = new Lineup(away);
            var lineups = Map.of(HOME, homeLine, AWAY, awayLine);
            var server = openingServer;
            int homePoints = 0;
            int awayPoints = 0;
            int target = set == 5 ? 15 : 25;
            int rallyNumber = 0;
            while (Math.max(homePoints, awayPoints) < target || Math.abs(homePoints - awayPoints) < 2) {
                rallyNumber++;
                var before = Map.of(HOME, homePoints, AWAY, awayPoints);
                var receiver = server.other();
                boolean attackSlump = scenario == Scenario.ATTACK_EFFICIENCY_SLUMP && set == 1 && rallyNumber <= 5;
                int forcedLosses = switch (scenario) {
                    case ROTATION_SIDEOUT_SLUMP, P2_SIDEOUT_SLUMP -> 6;
                    case P4_RECOVERY, ATTACK_EFFICIENCY_SLUMP -> 5;
                    default -> 0;
                };
                boolean slump = set == 1 && rallyNumber <= forcedLosses;
                Side winner = random.nextDouble() < 0.58 ? receiver : server;
                if (slump) {
                    winner = AWAY;
                }
                if (scenario == Scenario.P4_RECOVERY && set == 1 && rallyNumber == 6) {
                    winner = HOME;
                }
                if (Math.max(homePoints, awayPoints) >= 40 && homePoints != awayPoints) {
                    winner = homePoints > awayPoints ? HOME : AWAY;
                }
                var touches = play(random, lineups, server, winner, slump, attackSlump);
                if (winner == HOME) {
                    homePoints++;
                } else {
                    awayPoints++;
                }
                rallies.add(new Rally(rallies.size() + 1, set, rallyNumber, before,
                        Map.of(HOME, homePoints, AWAY, awayPoints), server, winner,
                        Map.of(HOME, homeLine.setterPosition(), AWAY, awayLine.setterPosition()),
                        Map.of(HOME, homeLine.snapshot(), AWAY, awayLine.snapshot()), touches));
                if (winner != server) {
                    lineups.get(winner).rotate();
                }
                server = winner;
            }
            if (homePoints > awayPoints) {
                homeSets++;
            } else {
                awaySets++;
            }
            openingServer = openingServer.other();
        }
        return new Match(id, Map.of(HOME, home, AWAY, away), rallies);
    }

    private List<Touch> play(Random random, Map<Side, Lineup> lines, Side serving, Side winner, boolean slump, boolean attackSlump) {
        var touches = new ArrayList<Touch>();
        var receiving = serving.other();
        var serveType = List.of("FLOAT_SERVE", "JUMP_FLOAT_SERVE", "JUMP_SERVE").get(random.nextInt(3));
        double serveOutcome = random.nextDouble();
        if (!slump && serveOutcome < 0.10) {
            boolean ace = winner == serving;
            touches.add(new Touch(1, serving, lines.get(serving).at(1), "SERVE", ace ? "#" : "=",
                    serveType, null, null, null));
            return touches;
        }
        touches.add(new Touch(1, serving, lines.get(serving).at(1), "SERVE", "+",
                serveType, null, null, null));
        add(touches, receiving, lines.get(receiving).backRow(random), "RECEPTION", slump ? "-" : "+");
        Side attacking = receiving;
        int continuations = slump ? 0 : random.nextInt(3);
        for (int i = 0; i < continuations; i++) {
            attack(random, touches, lines.get(attacking), attacking, "-");
            attacking = attacking.other();
            add(touches, attacking, lines.get(attacking).backRow(random), "DIG", "+");
        }
        if (attacking == winner) {
            attack(random, touches, lines.get(attacking), attacking, "#");
        } else if (slump || random.nextBoolean()) {
            attack(random, touches, lines.get(attacking), attacking, "/", attackSlump ? 2 : null);
            add(touches, winner, lines.get(winner).at(2 + random.nextInt(3)), "BLOCK", "#");
        } else {
            attack(random, touches, lines.get(attacking), attacking, "=");
        }
        return touches;
    }

    private void attack(Random random, List<Touch> touches, Lineup lineup, Side team, String evaluation) {
        attack(random, touches, lineup, team, evaluation, null);
    }

    private void attack(Random random, List<Touch> touches, Lineup lineup, Side team, String evaluation,
                        Integer forcedPosition) {
        add(touches, team, lineup.setter(), "SET", "+");
        int numberOfSet = touches.size();
        int position;
        do {
            position = forcedPosition == null ? 2 + random.nextInt(3) : forcedPosition;
        } while (position == lineup.setterPosition());
        double kind = random.nextDouble();
        String subtype = kind < 0.70 ? "HARD_SPIKE" : kind < 0.83 ? "SOFT_SPIKE" : "TIP";
        String code = FRONT_ROW_CODES.get(position - 2);
        touches.add(new Touch(numberOfSet + 1, team, lineup.at(position), "ATTACK", evaluation,
                position == 3 ? "QUICK_BALL" : "HIGH_BALL", subtype, code, numberOfSet));
    }

    private void add(List<Touch> touches, Side team, String player, String skill, String evaluation) {
        touches.add(new Touch(touches.size() + 1, team, player, skill, evaluation, null, null, null, null));
    }

    private static final class Lineup {
        private static final List<Integer> BACK_ROW = List.of(1, 5, 6);
        private final Team team;
        private int turns;

        private Lineup(Team team) {
            this.team = team;
        }

        private void rotate() {
            turns = (turns + 1) % 6;
        }

        private String at(int position) {
            return team.roster().get((position - 1 + turns) % 6).playerId();
        }

        private int setterPosition() {
            return Math.floorMod(3 - turns, 6) + 1;
        }

        private String setter() {
            return at(setterPosition());
        }

        private String backRow(Random random) {
            var eligible = BACK_ROW.stream().filter(position -> position != setterPosition()).toList();
            return at(eligible.get(random.nextInt(eligible.size())));
        }

        private Map<Integer, String> snapshot() {
            var positions = new HashMap<Integer, String>();
            for (int position = 1; position <= 6; position++) {
                positions.put(position, at(position));
            }
            return Map.copyOf(positions);
        }
    }
}
