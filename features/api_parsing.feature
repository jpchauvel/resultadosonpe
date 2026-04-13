Feature: ONPE API Response Parsing
  As a developer
  I want to parse ONPE API responses into typed models
  So that the TUI can display structured election data

  Scenario: Parse presidential election candidates
    Given the ONPE API returns presidential candidates data
    When the response is parsed into Candidate models
    Then there should be 36 candidates
    And each candidate should have a party name
    And each candidate should have a candidate name
    And all vote counts should be non-negative numbers

  Scenario: Parse congressional party results
    Given the ONPE API returns senators candidates data
    When the response is parsed into Candidate models
    Then there should be 35 parties
    And each party should have a name
    But no party should have a candidate name

  Scenario: Parse vote counting totals
    Given the ONPE API returns totals for presidential election
    When the totals are parsed into a Totals model
    Then the total records count should be greater than zero
    And the update timestamp should be a valid datetime

  Scenario: Parse active electoral process
    Given the ONPE API returns the active electoral process
    When the process is parsed into an ElectoralProcess model
    Then the process id should be 2
    And the main election id should be 10

  Scenario: Handle empty candidates response
    Given the ONPE API returns an empty data list for candidates
    When the response is parsed
    Then the result should be an empty list
    And no error should be raised
