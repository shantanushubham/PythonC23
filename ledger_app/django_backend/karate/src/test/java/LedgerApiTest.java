import com.intuit.karate.junit5.Karate;

class LedgerApiTest {

    @Karate.Test
    Karate testEntireApp() {
        return Karate.run(
                "classpath:health",
                "classpath:auth",
                "classpath:users",
                "classpath:wallets",
                "classpath:bankaccounts",
                "classpath:transactions"
        );
    }
}
