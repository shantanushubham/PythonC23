Feature: Wallets API

  Scenario: Wallet endpoints require a token
    Given url baseUrl + '/api/wallets/'
    When method get
    Then status 401
    Given url baseUrl + '/api/wallets/me/'
    When method get
    Then status 401

  Scenario: GET /api/wallets/me/ returns the caller's wallet
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.id == account.wallet.id
    And match response.email == account.email
    And match response.balance == '0.00'
    And match response.created_at == '#string'
    And match response.updated_at == '#string'

  Scenario: A user only sees their own wallet
    * def other = call read('classpath:helpers/signup.feature')
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/wallets/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.count == 1
    And match response.results[0].id == account.wallet.id
    Given url baseUrl + '/api/wallets/' + account.wallet.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    Given url baseUrl + '/api/wallets/' + other.wallet.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 404

  Scenario: Wallets are read-only through the API
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/wallets/'
    And header Authorization = 'Bearer ' + account.access
    And request {}
    When method post
    Then status 405
    Given url baseUrl + '/api/wallets/' + account.wallet.id + '/'
    And header Authorization = 'Bearer ' + account.access
    And request { balance: '999.00' }
    When method patch
    Then status 405
    Given url baseUrl + '/api/wallets/' + account.wallet.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method delete
    Then status 405

  Scenario: Staff can list and retrieve every wallet
    * def other = call read('classpath:helpers/signup.feature')
    * def staff = call read('classpath:helpers/login.feature') { email: '#(staffEmail)', password: '#(password)' }
    Given url baseUrl + '/api/wallets/'
    And header Authorization = 'Bearer ' + staff.access
    When method get
    Then status 200
    And match response.count == '#? _ >= 2'
    Given url baseUrl + '/api/wallets/' + other.wallet.id + '/'
    And header Authorization = 'Bearer ' + staff.access
    When method get
    Then status 200
    And match response.email == other.email
