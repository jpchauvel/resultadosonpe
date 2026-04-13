Feature: ONPE API Response Parsing
  As a developer
  I want to parse ONPE API responses into typed models
  So that the TUI can display structured election data

  Scenario: Parse presidential election candidates
    Given the ONPE API returns presidential participantes data
    When the response is parsed into Participante models
    Then there should be 36 candidates
    And each candidate should have a party name
    And each candidate should have a candidate name
    And all vote counts should be non-negative numbers

  Scenario: Parse congressional party results
    Given the ONPE API returns senadores participantes data
    When the response is parsed into Participante models
    Then there should be 35 parties
    And each party should have a name
    But no party should have a candidate name

  Scenario: Parse vote counting totals
    Given the ONPE API returns totals for presidential election
    When the totals are parsed into a Totales model
    Then the total actas count should be greater than zero
    And the update timestamp should be a valid datetime

  Scenario: Parse proceso electoral activo
    Given the ONPE API returns the active electoral process
    When the proceso is parsed into a ProcesoElectoral model
    Then the process id should be 2
    And the principal election id should be 10

  Scenario: Handle empty participantes response
    Given the ONPE API returns an empty data list for participantes
    When the response is parsed
    Then the result should be an empty list
    And no error should be raised
