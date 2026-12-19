Feature: Authentication API

  Background:
    * def userPassword = password

  Scenario: Signup creates a user, wallet tokens, and lower-cases the email
    * def email = uniqueEmail('Signup')
    Given url baseUrl + '/api/auth/signup/'
    And request { email: '#(email)', password: '#(userPassword)', confirm_password: '#(userPassword)', first_name: 'Ada', last_name: 'Lovelace' }
    When method post
    Then status 201
    And match response.access == '#string'
    And match response.refresh == '#string'
    And match response.user.email == email.toLowerCase()
    And match response.user.first_name == 'Ada'
    And match response.user.last_name == 'Lovelace'
    And match response.user.is_active == true
    And match response.user !contains { password: '#present' }
    * def access = response.access
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + access
    When method get
    Then status 200
    And match response.balance == '0.00'
    And match response.email == email.toLowerCase()

  Scenario: Duplicate signup is rejected regardless of email case
    * def account = call read('classpath:helpers/signup.feature') { email: '#(uniqueEmail("dup"))' }
    Given url baseUrl + '/api/auth/signup/'
    And request { email: '#(account.email.toUpperCase())', password: '#(userPassword)', confirm_password: '#(userPassword)' }
    When method post
    Then status 400

  Scenario: Signup rejects mismatched or weak passwords
    Given url baseUrl + '/api/auth/signup/'
    And request { email: '#(uniqueEmail("mismatch"))', password: '#(userPassword)', confirm_password: 'different' }
    When method post
    Then status 400
    Given url baseUrl + '/api/auth/signup/'
    And request { email: '#(uniqueEmail("weak"))', password: 'password', confirm_password: 'password' }
    When method post
    Then status 400

  Scenario: Login succeeds with email case-insensitivity and fails with a wrong password
    * def account = call read('classpath:helpers/signup.feature') { email: '#(uniqueEmail("login"))' }
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(account.email.toUpperCase())', password: '#(userPassword)' }
    When method post
    Then status 200
    And match response.access == '#string'
    And match response.refresh == '#string'
    And match response.user.email == account.email
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(account.email)', password: 'wrong-password' }
    When method post
    Then status 400

  Scenario: Refresh rotates tokens and logout blacklists the refresh token
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/auth/refresh/'
    And request { refresh: '#(account.refresh)' }
    When method post
    Then status 200
    And match response.access == '#string'
    And match response.refresh == '#string'
    * def rotatedRefresh = response.refresh
    Given url baseUrl + '/api/auth/logout/'
    And header Authorization = 'Bearer ' + account.access
    And request { refresh: '#(rotatedRefresh)' }
    When method post
    Then status 205
    Given url baseUrl + '/api/auth/refresh/'
    And request { refresh: '#(rotatedRefresh)' }
    When method post
    Then status 401

  Scenario: Logout requires auth and rejects an invalid refresh token
    Given url baseUrl + '/api/auth/logout/'
    And request { refresh: 'not-a-token' }
    When method post
    Then status 401
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/auth/logout/'
    And header Authorization = 'Bearer ' + account.access
    And request { refresh: 'not-a-token' }
    When method post
    Then status 400

  Scenario: Change password requires a token and the current password
    Given url baseUrl + '/api/auth/change-password/'
    And request { old_password: '#(userPassword)', new_password: 'An0ther-Str0ng-Pw!' }
    When method post
    Then status 401
    * def account = call read('classpath:helpers/signup.feature')
    * def newPassword = 'An0ther-Str0ng-Pw!'
    Given url baseUrl + '/api/auth/change-password/'
    And header Authorization = 'Bearer ' + account.access
    And request { old_password: 'not-the-password', new_password: '#(newPassword)' }
    When method post
    Then status 400
    Given url baseUrl + '/api/auth/change-password/'
    And header Authorization = 'Bearer ' + account.access
    And request { old_password: '#(userPassword)', new_password: 'password' }
    When method post
    Then status 400
    Given url baseUrl + '/api/auth/change-password/'
    And header Authorization = 'Bearer ' + account.access
    And request { old_password: '#(userPassword)', new_password: '#(newPassword)' }
    When method post
    Then status 200
    And match response.detail == 'Password updated.'
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(account.email)', password: '#(userPassword)' }
    When method post
    Then status 400
    Given url baseUrl + '/api/auth/login/'
    And request { email: '#(account.email)', password: '#(newPassword)' }
    When method post
    Then status 200
