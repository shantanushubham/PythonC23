Feature: Health check and request middleware

  Scenario: GET /api/health-check/ returns ok without authentication
    Given url baseUrl + '/api/health-check/'
    When method get
    Then status 200
    And match header Content-Type contains 'application/json'
    And match header MyHeader == 'Shantanu'
    And match response == { status: 'ok' }

  Scenario: COPY requests are blocked
    * def result = karate.http(baseUrl + '/api/health-check/').invoke('COPY')
    * match result.status == 405
    * match result.body == 'Not allowed'
