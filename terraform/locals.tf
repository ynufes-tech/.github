locals {
  core_members_2022 = [
    "Shion1305",
  ]

  core_members_2023 = [
    "HashikawaNana",
    "Shion1305",
    "hayato19",
    "hinata0629",
    "shuma7",
    "tomoyahiroe",
  ]

  core_members_2024 = [
    "aguri1102",
    "akari4455",
    "fujisawakanon",
    "hayato19",
    "hinata0629",
    "ma2192006",
    "shuma7",
  ]

  core_members_2025 = [
    "aguri1102",
    "akari4455",
    "fujisawakanon",
    "Hasegawa18",
    "huugayamashita",
    "Issy0507",
    "ma2192006",
    "Sakiho-Ishii",
    "somanosuke",
  ]

  core_members_2026 = [
    "Hasegawa18",
    "huugayamashita",
    "Issy0507",
    "MTowa",
    "somanosuke",
  ]

  all_members_maintainers = [
    "Shion1305",
  ]

  all_members_union = toset(concat(
    local.core_members_2022,
    local.core_members_2023,
    local.core_members_2024,
    local.core_members_2025,
    local.core_members_2026,
  ))

  all_members = {
    for username in local.all_members_union :
    username => contains(local.all_members_maintainers, username) ? "maintainer" : "member"
  }
}
