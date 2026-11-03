import org.springframework.context.annotation.Configuration;
import org.springframework.test.context.ContextConfiguration;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.TestContextManager;

class Boot4DynamicPropertiesProbe {
    interface InterfaceProperties {
        @DynamicPropertySource
        static void properties(DynamicPropertyRegistry registry) {
            registry.add("audit.dynamic", () -> "interface");
        }
    }

    abstract static class BaseProperties {
        @DynamicPropertySource
        static void properties(DynamicPropertyRegistry registry) {
            registry.add("audit.dynamic", () -> "base");
        }
    }

    @Configuration(proxyBeanMethods = false)
    static class Config { }

    @ContextConfiguration(classes = Config.class)
    static class InterfaceTest implements InterfaceProperties { }

    @ContextConfiguration(classes = Config.class)
    static class BaseTest extends BaseProperties { }

    public static void main(String[] args) throws Exception {
        for (Class<?> test : new Class<?>[] {InterfaceTest.class, BaseTest.class}) {
            String value = new TestContextManager(test).getTestContext().getApplicationContext()
                    .getEnvironment().getProperty("audit.dynamic");
            System.out.println(test.getSimpleName() + ": audit.dynamic=" + value);
        }
    }
}