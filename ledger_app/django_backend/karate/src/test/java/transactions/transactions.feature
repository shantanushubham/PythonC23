Feature: Transactions API

  Scenario: Transaction endpoints require a token
    Given url baseUrl + '/api/transactions/'
    When method get
    Then status 401

  Scenario: Bank deposit credits the wallet and records completed bank metadata
    * def account = call read('classpath:helpers/signup.feature')
    * def bank = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + account.access
    And request
      """
      {
        transaction_type: 'BANK',
        bank_account: '#(bank.bankAccount.id)',
        receiver_wallet: '#(account.wallet.id)',
        amount: '50.00',
        status: 'pending',
        bank_status: 'failed'
      }
      """
    When method post
    Then status 201
    And match response.txn_id == '#uuid'
    And match response.sender_wallet == null
    And match response.receiver_wallet == account.wallet.id
    And match response.amount == '50.00'
    And match response.transaction_type == 'BANK'
    And match response.bank_account_id == bank.bankAccount.id
    And match response.bank_status == 'completed'
    * def txnId = response.txn_id
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.balance == '50.00'
    Given url baseUrl + '/api/transactions/' + txnId + '/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.bank_status == 'completed'
    And match response.bank_account_id == bank.bankAccount.id

  Scenario: Bank withdrawal debits the wallet
    * def account = call read('classpath:helpers/signup.feature')
    * def bank = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(account.access)', bankAccountId: '#(bank.bankAccount.id)', walletId: '#(account.wallet.id)', amount: '100.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + account.access
    And request
      """
      {
        transaction_type: 'BANK',
        bank_account: '#(bank.bankAccount.id)',
        sender_wallet: '#(account.wallet.id)',
        amount: '40.00',
        remarks: 'atm'
      }
      """
    When method post
    Then status 201
    And match response.sender_wallet == account.wallet.id
    And match response.receiver_wallet == null
    And match response.remarks == 'atm'
    And match response.bank_status == 'completed'
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + account.access
    When method get
    Then status 200
    And match response.balance == '60.00'

  Scenario: Bank transfers reject invalid wallet combinations and foreign accounts
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * def bobBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(bob.access)', accountNumber: '999999999999' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', bank_account: '#(aliceBank.bankAccount.id)', sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(alice.wallet.id)', amount: '10.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', bank_account: '#(aliceBank.bankAccount.id)', amount: '10.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', receiver_wallet: '#(alice.wallet.id)', amount: '10.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', bank_account: '#(bobBank.bankAccount.id)', receiver_wallet: '#(alice.wallet.id)', amount: '10.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', bank_account: '#(aliceBank.bankAccount.id)', receiver_wallet: '#(bob.wallet.id)', amount: '10.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'BANK', bank_account: '#(aliceBank.bankAccount.id)', sender_wallet: '#(alice.wallet.id)', amount: '10.00' }
    When method post
    Then status 400

  Scenario: Wallet transfer moves balances and defaults remarks to null
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(alice.access)', bankAccountId: '#(aliceBank.bankAccount.id)', walletId: '#(alice.wallet.id)', amount: '100.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '10.00' }
    When method post
    Then status 201
    And match response.txn_id == '#uuid'
    And match response.remarks == null
    And match response.transaction_type == 'WALLET'
    And match response.bank_account_id == null
    And match response.bank_status == null
    * def txnId = response.txn_id
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + alice.access
    When method get
    Then status 200
    And match response.balance == '90.00'
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + bob.access
    When method get
    Then status 200
    And match response.balance == '10.00'
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + bob.access
    When method get
    Then status 200
    And match response.count == 1
    And match response.results[0].txn_id == txnId

  Scenario: Wallet transfers reject insufficient funds, non-positive amounts, and invalid wallets
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(alice.access)', bankAccountId: '#(aliceBank.bankAccount.id)', walletId: '#(alice.wallet.id)', amount: '20.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '999.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '0.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '-5.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(bob.wallet.id)', receiver_wallet: '#(alice.wallet.id)', amount: '5.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(alice.wallet.id)', amount: '5.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', amount: '5.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + alice.access
    When method get
    Then status 200
    And match response.balance == '20.00'

  Scenario: Clients cannot create cashback or delete a transaction
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(alice.access)', bankAccountId: '#(aliceBank.bankAccount.id)', walletId: '#(alice.wallet.id)', amount: '50.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { transaction_type: 'CASHBACK', receiver_wallet: '#(alice.wallet.id)', amount: '1.00' }
    When method post
    Then status 400
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '10.00', remarks: 'lunch' }
    When method post
    Then status 201
    * def txnId = response.txn_id
    Given url baseUrl + '/api/transactions/' + txnId + '/'
    And header Authorization = 'Bearer ' + alice.access
    When method delete
    Then status 405

  Scenario: PATCH updates remarks only
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def carol = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(alice.access)', bankAccountId: '#(aliceBank.bankAccount.id)', walletId: '#(alice.wallet.id)', amount: '50.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '10.00', remarks: 'lunch' }
    When method post
    Then status 201
    * def txnId = response.txn_id
    Given url baseUrl + '/api/transactions/' + txnId + '/'
    And header Authorization = 'Bearer ' + alice.access
    And request { remarks: 'dinner', amount: '1.00', sender_wallet: '#(bob.wallet.id)', receiver_wallet: '#(alice.wallet.id)' }
    When method patch
    Then status 200
    And match response.remarks == 'dinner'
    And match response.amount == '10.00'
    And match response.sender_wallet == alice.wallet.id
    And match response.receiver_wallet == bob.wallet.id
    Given url baseUrl + '/api/wallets/me/'
    And header Authorization = 'Bearer ' + alice.access
    When method get
    Then status 200
    And match response.balance == '40.00'
    Given url baseUrl + '/api/transactions/' + txnId + '/'
    And header Authorization = 'Bearer ' + carol.access
    When method get
    Then status 404
    Given url baseUrl + '/api/transactions/' + txnId + '/'
    And header Authorization = 'Bearer ' + carol.access
    And request { remarks: 'nope' }
    When method patch
    Then status 404

  Scenario: List includes sent and received rows, supports BANK filter, and hides unrelated history
    * def alice = call read('classpath:helpers/signup.feature')
    * def bob = call read('classpath:helpers/signup.feature')
    * def carol = call read('classpath:helpers/signup.feature')
    * def aliceBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(alice.access)' }
    * def bobBank = call read('classpath:helpers/add-bank-account.feature') { access: '#(bob.access)' }
    * def deposit = call read('classpath:helpers/deposit.feature') { access: '#(alice.access)', bankAccountId: '#(aliceBank.bankAccount.id)', walletId: '#(alice.wallet.id)', amount: '50.00' }
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + alice.access
    And request { sender_wallet: '#(alice.wallet.id)', receiver_wallet: '#(bob.wallet.id)', amount: '10.00' }
    When method post
    Then status 201
    * def walletTxnId = response.txn_id
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + bob.access
    When method get
    Then status 200
    And match response.count == 1
    Given url baseUrl + '/api/transactions/?type=BANK'
    And header Authorization = 'Bearer ' + alice.access
    When method get
    Then status 200
    And match response.count == 1
    And match response.results[0].txn_id == deposit.deposit.txn_id
    And match response.results[0].transaction_type == 'BANK'
    Given url baseUrl + '/api/transactions/'
    And header Authorization = 'Bearer ' + carol.access
    When method get
    Then status 200
    And match response.count == 0
    Given url baseUrl + '/api/transactions/' + walletTxnId + '/'
    And header Authorization = 'Bearer ' + carol.access
    When method get
    Then status 404
    * match bobBank.bankAccount.id == '#number'

  Scenario: A bank account with transaction history cannot be deleted
    * def account = call read('classpath:helpers/signup.feature')
    * def bank = call read('classpath:helpers/add-bank-account.feature') { access: '#(account.access)' }
    * call read('classpath:helpers/deposit.feature') { access: '#(account.access)', bankAccountId: '#(bank.bankAccount.id)', walletId: '#(account.wallet.id)', amount: '25.00' }
    Given url baseUrl + '/api/bank-accounts/' + bank.bankAccount.id + '/'
    And header Authorization = 'Bearer ' + account.access
    When method delete
    Then status 409
    And match response.detail == 'This bank account has transaction history and cannot be removed.'

  Scenario: Direct /api/bank-transactions/ route is not exposed
    * def account = call read('classpath:helpers/signup.feature')
    Given url baseUrl + '/api/bank-transactions/'
    And header Authorization = 'Bearer ' + account.access
    And request {}
    When method post
    Then status 404
