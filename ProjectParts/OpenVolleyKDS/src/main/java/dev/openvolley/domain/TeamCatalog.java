package dev.openvolley.domain;

import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

import static dev.openvolley.domain.Match.*;

public final class TeamCatalog {
    private static final Map<String, Team> TEAMS = Map.of(
            "MAVI", team("MAVI", "Mavi Takım"),
            "KIRMIZI", team("KIRMIZI", "Kırmızı Takım"),
            "YESIL", team("YESIL", "Yeşil Takım"));

    private TeamCatalog() {}

    public static Team find(String id) {
        return TEAMS.get(id);
    }

    private static Team team(String id, String name) {
        var roles = List.of("OPPOSITE", "MIDDLE_BLOCKER", "OUTSIDE_HITTER",
                "SETTER", "MIDDLE_BLOCKER", "OUTSIDE_HITTER");
        var roster = IntStream.rangeClosed(1, 6)
                .mapToObj(n -> new Player(id + "-" + n, n, roles.get(n - 1))).toList();
        return new Team(id, name, roster);
    }
}
