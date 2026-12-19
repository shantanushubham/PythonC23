function fn() {
  var config = {
    baseUrl: karate.properties['baseUrl'] || 'http://127.0.0.1:8001',
    password: 'Str0ng-Passw0rd!',
    staffEmail: 'staff@example.com',
    uniqueEmail: function(prefix) {
      return prefix + '-' + java.util.UUID.randomUUID() + '@example.com';
    }
  };
  karate.configure('connectTimeout', 5000);
  karate.configure('readTimeout', 5000);
  return config;
}
