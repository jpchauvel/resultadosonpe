Feature: Error Handling for Resilient Operation
  As a user
  I want the app to handle API errors gracefully
  So that temporary network issues do not crash the application

  Scenario: API returns HTTP 204 No Content
    Given the ONPE API returns HTTP status 204 for an election
    When the response is processed by the API client
    Then an empty list should be returned
    And no exception should be raised

  Scenario: API returns HTTP 500 Server Error
    Given the ONPE API returns HTTP status 500 for an election
    When the response is processed by the API client
    Then the client should handle the error gracefully
    And no unhandled exception should propagate

  Scenario: API connection timeout
    Given the ONPE API connection times out
    When the API client attempts to fetch data
    Then the client should handle the timeout gracefully
    And no unhandled exception should propagate
