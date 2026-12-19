@ignore
Feature: Fund a wallet with a bank deposit

  Scenario:
    * def amount = typeof amount == 'undefined' ? '100.00' : amount
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + access
    And request
      """
      {
        transaction_type: 'BANK',
        bank_account: '#(bankAccountId)',
        receiver_wallet: '#(walletId)',
        amount: '#(amount)'
      }
      """
    When method post
    Then status 201
    * def deposit = response
