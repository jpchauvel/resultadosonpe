Feature: Data Transformation for Chart Display
  As a developer
  I want to transform raw election data into chart-ready format
  So that the TUI can display sorted, truncated results in bar charts

  Scenario: Select top 10 candidates from presidential results
    Given presidential results with 36 candidates
    When top 10 are selected by valid votes
    Then exactly 10 candidates should be returned
    And they should be sorted in descending vote order
    And the first candidate should have the most votes

  Scenario: Select all when fewer than 10 results exist
    Given election results with only 5 candidates
    When top 10 are selected by valid votes
    Then exactly 5 candidates should be returned
    And they should be sorted in descending vote order

  Scenario: Truncate long party names for display
    Given a party named "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"
    When the name is formatted for display with max 25 characters
    Then the result should be at most 25 characters long
    And the result should end with "…"

  Scenario: Short party names are not truncated
    Given a party named "FUERZA POPULAR"
    When the name is formatted for display with max 25 characters
    Then the result should equal "FUERZA POPULAR"

  Scenario: Extract display name for presidential candidate
    Given a presidential candidate named "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"
    When the display name is extracted
    Then the result should not be empty
    And the result should be shorter than the full name

  Scenario: Format percentage for display
    Given a vote percentage value of 24.707
    When formatted as a display percentage
    Then the result should be "24.71%"

  Scenario: Prepare chart data includes percentages
    Given presidential results with 36 candidates
    When chart data is prepared for 10 candidates
    Then the chart data should contain 10 labels
    And the chart data should contain 10 values
    And the chart data should contain 10 percentages
