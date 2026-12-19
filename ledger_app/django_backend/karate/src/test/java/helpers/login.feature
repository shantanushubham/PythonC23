@ignore
Feature: Log in and load the caller's wallet

  Scenario:
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(email)', password: '#(password)' }
    When method post
    Then status 200
    * def access = response.access
    * def refresh = response.refresh
    * def user = response.user
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + access
    When method get
    Then status 200
    * def wallet = response
