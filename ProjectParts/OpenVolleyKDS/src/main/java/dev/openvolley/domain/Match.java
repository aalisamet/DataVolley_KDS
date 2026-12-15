package dev.openvolley.domain;

import java.util.List;
import java.util.Map;

public record Match(String id, Map<Side, Team> teams, List<Rally> rallies) {
    public Match {
        teams = Map.copyOf(teams);
        rallies = List.copyOf(rallies);
    }

    public enum Side {
        HOME, AWAY;

        public Side other() {
            return this == HOME ? AWAY : HOME;
        }
    }

    public enum Scenario { NORMAL, ROTATION_SIDEOUT_SLUMP, P2_SIDEOUT_SLUMP, P4_RECOVERY, ATTACK_EFFICIENCY_SLUMP }

    public record Team(String teamId, String name, List<Player> roster) {
        public Team {
            roster = List.copyOf(roster);
        }
    }

    public record Player(String playerId, int number, String role) {}

    public record Rally(
            int sequence, int setNumber, int rallyNumberInSet,
            Map<Side, Integer> scoreBefore, Map<Side, Integer> scoreAfter,
            Side servingTeam, Side winnerTeam, Map<Side, Integer> setterPositionBefore,
            Map<Side, Map<Integer, String>> lineupBefore, List<Touch> touches) {
        public Rally {
            touches = List.copyOf(touches);
        }
    }

    public record Touch(int index, Side team, String playerId, String skill,
                        String evaluationCode, String skillType, String skillSubtype,
                        String attackCode, Integer precedingSetIndex) {}
}
