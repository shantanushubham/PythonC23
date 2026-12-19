Feature: Users API

  Scenario: User endpoints require a token
    Given url baseUrl + '/api/users/me/'
    When method get
    Then status 401
    Given url baseUrl + '/api/users/'
    When method get
    Then status 401

  Scenario: GET /api/users/me/ returns the caller without a password
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/users/me/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.email == account.email
    And match response.id == account.user.id
    And match response !contains { password: '#present' }

  Scenario: PATCH /api/users/me/ updates profile and lower-cases email
    * def account = call read('classpath:helpers/signup.feature')
    * def newEmail = uniqueEmail('renamed')
    Given url baseUrl + '/api/users/me/'
    And header Authorization = 'Bearer ' + account.access
    And request { email: '#(newEmail.toUpperCase())', first_name: 'Grace' }
    When method patch
    Then status 200
    And match response.email == newEmail
    And match response.first_name == 'Grace'

  Scenario: A user only sees their own record
    * def other = call read('classpath:helpers/signup.feature')
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/users/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.count == 1
    And match response.results[0].id == account.user.id
    Given url baseUrl + '/api/users/' + other.user.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 404
    Given url baseUrl + '/api/users/' + other.user.id + '/'
    And header Authorization = 'Bearer ' + account.access
    And request { first_name: 'Nope' }
    When method patch
    Then status 404

  Scenario: Creating a user through /api/users/ is disabled
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/users/'
    And header Authorization = 'Bearer ' + account.access
    And request {}
    When method post
    Then status 405
    And match response.detail == 'Use /api/auth/signup/ to create a user.'

  Scenario: Email updates cannot reuse another user's email
    * def other = call read('classpath:helpers/signup.feature')
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/users/me/'
    And header Authorization = 'Bearer ' + account.access
    And request { email: '#(other.email.toUpperCase())' }
    When method patch
    Then status 400

  Scenario: DELETE deactivates the user and blocks later login
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/users/' + account.user.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method delete
    Then status 204
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(account.email)', password: '#(password)' }
    When method post
    Then status 400

  Scenario: Staff can list and retrieve every user
    * def other = call read('classpath:helpers/signup.feature')
    * def staff = call read('classpath:helpers/login.feature') { email: '#(staffEmail)', password: '#(password)' }
    Given url baseUrl + '/api/users/'
    And header Authorization = 'Bearer ' + staff.access
    When method get
    Then status 200
    And match response.count == '#? _ >= 2'
    Given url baseUrl + '/api/users/' + other.user.id + '/'
    And header Authorization = 'Bearer ' + staff.access
    When method get
    Then status 200
    And match response.email == other.email
