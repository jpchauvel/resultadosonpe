Feature: Chart Navigation
  As a user viewing election results
  I want to page through candidates using navigation buttons
  So that I can see all candidates beyond the initial window

  Scenario: Initial view shows first 10 candidates
    Given election results with 25 candidates
    When the chart displays the data
    Then the chart should show candidates 1 through 10
    And the chart offset should be 0

  Scenario: Scroll right shows next page
    Given election results with 25 candidates
    When the chart displays the data
    And the user scrolls right
    Then the chart should show candidates 11 through 20
    And the chart offset should be 10

  Scenario: Scroll left returns to previous page
    Given election results with 25 candidates
    When the chart displays the data
    And the user scrolls right
    And the user scrolls left
    Then the chart should show candidates 1 through 10
    And the chart offset should be 0

  Scenario: Scroll right stops at last page
    Given election results with 25 candidates
    When the chart displays the data
    And the user scrolls right 3 times
    Then the chart offset should be 15

  Scenario: Scroll left stops at beginning
    Given election results with 25 candidates
    When the chart displays the data
    And the user scrolls left
    Then the chart offset should be 0

  Scenario: No scrolling when data fits in one page
    Given election results with 8 candidates
    When the chart displays the data
    And the user scrolls right
    Then the chart offset should be 0
    And there should be no next page

  Scenario: New data resets scroll position
    Given election results with 25 candidates
    When the chart displays the data
    And the user scrolls right
    And new data with 15 candidates is loaded
    Then the chart offset should be 0

  Scenario: Leading party appears first in chart
    Given election results with 25 candidates
    When the chart displays the data
    Then the chart data is ordered with the leading party first
