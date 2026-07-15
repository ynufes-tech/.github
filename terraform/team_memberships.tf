resource "github_team_members" "core_members_2022" {
  team_id = github_team.core_members_2022.id

  dynamic "members" {
    for_each = toset(local.core_members_2022)
    content {
      username = members.value
      role     = "member"
    }
  }
}

resource "github_team_members" "core_members_2023" {
  team_id = github_team.core_members_2023.id

  dynamic "members" {
    for_each = toset(local.core_members_2023)
    content {
      username = members.value
      role     = "member"
    }
  }
}

resource "github_team_members" "core_members_2024" {
  team_id = github_team.core_members_2024.id

  dynamic "members" {
    for_each = toset(local.core_members_2024)
    content {
      username = members.value
      role     = "member"
    }
  }
}

resource "github_team_members" "core_members_2025" {
  team_id = github_team.core_members_2025.id

  dynamic "members" {
    for_each = toset(local.core_members_2025)
    content {
      username = members.value
      role     = "member"
    }
  }
}

resource "github_team_members" "core_members_2026" {
  team_id = github_team.core_members_2026.id

  dynamic "members" {
    for_each = toset(local.core_members_2026)
    content {
      username = members.value
      role     = "member"
    }
  }
}

resource "github_team_members" "all_members" {
  team_id = github_team.all_members.id

  dynamic "members" {
    for_each = local.all_members
    content {
      username = members.key
      role     = members.value
    }
  }
}
