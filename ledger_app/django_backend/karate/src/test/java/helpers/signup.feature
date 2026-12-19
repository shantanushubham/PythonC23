@ignore
Feature: Sign up a user and load their wallet

  Scenario:
    * def email = typeof email == 'undefined' ? uniqueEmail('user') : email
    * def password = typeof password == 'undefined' ? karate.get('password') : password
    Given url baseUrl + '/api/auth/signup/'
    And request { email: '#(email)', password: '#(password)', confirm_password: '#(password)', first_name: 'Karate', last_name: 'User' }
    When method post
    Then status 201
    * def access = response.access
    * def refresh = response.refresh
    * def user = response.user
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + access
    When method get
    Then status 200
    * def wallet = response
