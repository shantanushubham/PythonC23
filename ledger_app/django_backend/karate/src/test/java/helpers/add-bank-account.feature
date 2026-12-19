@ignore
Feature: Link a bank account for the authenticated user

  Scenario:
    * def accountNumber = typeof accountNumber == 'undefined' ? '123456789012' : accountNumber
    Given url baseUrl + '/api/bank-accounts/'
    And header Authorization = 'Bearer ' + access
    And request
      """
      {
        account_holder_name: 'Karate User',
        bank_name: 'HDFC Bank',
        account_number: '#(accountNumber)',
        ifsc_code: 'hdfc0001234',
        account_type: 'savings'
      }
      """
    When method post
    Then status 201
    * def bankAccount = response
