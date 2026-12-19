Feature: Bank accounts API

  Scenario: Bank account endpoints require a token
    Given url baseUrl + '/api/bank-accounts/'
    When method get
    Then status 401
    Given url baseUrl + '/api/bank-accounts/'
    And request { account_holder_name: 'A', bank_name: 'HDFC', account_number: '123456789012', ifsc_code: 'HDFC0001234' }
    When method post
    Then status 401

  Scenario: Create normalizes IFSC and ignores a spoofed owner
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    And request
      """
      {
        user: 999,
        account_holder_name: 'Karate User',
        bank_name: 'HDFC Bank',
        account_number: '123456789012',
        ifsc_code: 'hdfc0001234',
        account_type: 'savings'
      }
      """
    When method post
    Then status 201
    And match response.ifsc_code == 'HDFC0001234'
    And match response.account_number == '123456789012'
    And match response.id == '#number'
    * def bankAccountId = response.id
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.count == 1
    And match response.results[0].id == bankAccountId

  Scenario: A user can link multiple accounts but not the same account twice
    * def account = call read('classpath:helpers/signup.feature')
    * call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)', accountNumber: '123456789012' }
    * call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)', accountNumber: '999999999999' }
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.count == 2
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    And request
      """
      {
        account_holder_name: 'Karate User',
        bank_name: 'HDFC Bank',
        account_number: '123456789012',
        ifsc_code: 'HDFC0001234',
        account_type: 'savings'
      }
      """
    When method post
    Then status 400

  Scenario: Two users may link the same real-world account
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * call read('classpath:helpers/add-bank-account.feature') { access: '#(bob.access)' }

  Scenario: Invalid account number, IFSC, or type is rejected
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    And request { account_holder_name: 'A', bank_name: 'HDFC', account_number: '12ab', ifsc_code: 'HDFC0001234', account_type: 'savings' }
    When method post
    Then status 400
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    And request { account_holder_name: 'A', bank_name: 'HDFC', account_number: '123456789012', ifsc_code: 'BAD', account_type: 'savings' }
    When method post
    Then status 400
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + account.access
    And request { account_holder_name: 'A', bank_name: 'HDFC', account_number: '123456789012', ifsc_code: 'HDFC0001234', account_type: 'crypto' }
    When method post
    Then status 400

  Scenario: Owner can retrieve, update, and delete a bank account
    * def account = call read('classpath:helpers/signup.feature')
    * def created = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)' }
    * def bankAccountId = created.bankAccount.id
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.bank_name == 'HDFC Bank'
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + account.access
    And request { bank_name: 'ICICI' }
    When method patch
    Then status 200
    And match response.bank_name == 'ICICI'
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + account.access
    And request
      """
      {
        account_holder_name: 'Karate User',
        bank_name: 'SBI',
        account_number: '123456789012',
        ifsc_code: 'HDFC0001234',
        account_type: 'savings'
      }
      """
    When method put
    Then status 200
    And match response.bank_name == 'SBI'
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + account.access
    When method delete
    Then status 204
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 404

  Scenario: A user cannot read or change another user's bank account
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def created = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * def bankAccountId = created.bankAccount.id
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + bob.access
    When method get
    Then status 200
    And match response.count == 0
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + bob.access
    When method get
    Then status 404
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + bob.access
    And request { bank_name: 'X' }
    When method patch
    Then status 404
    Given url baseUrl + '/api/bank-accounts/' + bankAccountId + '/'
    And header Authorization = 'Bearer ' + bob.access
    When method delete
    Then status 404

  Scenario: Updating an account cannot duplicate another of the caller's accounts
    * def account = call read('classpath:helpers/signup.feature')
    * def first = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)', accountNumber: '123456789012' }
    * def second = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)', accountNumber: '999999999999' }
    Given url baseUrl + '/api/bank-accounts/' + second.bankAccount.id + '/'
    And header Authorization = 'Bearer ' + account.access
    And request { account_number: '123456789012', ifsc_code: 'HDFC0001234' }
    When method patch
    Then status 400
    Given url baseUrl + '/api/bank-accounts/' + second.bankAccount.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.account_number == '999999999999'
    And match first.bankAccount.account_number == '123456789012'
