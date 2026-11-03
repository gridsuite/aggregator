import org.springframework.http.HttpStatus;

class Boot4HttpStatusProbe {
    public static void main(String[] args) {
        HttpStatus actual = HttpStatus.valueOf(422);
        System.out.println("valueOf(422): " + actual);
        System.out.println("equals(UNPROCESSABLE_ENTITY): " + actual.equals(HttpStatus.UNPROCESSABLE_ENTITY));
        System.out.println("isSameCodeAs(UNPROCESSABLE_ENTITY): " + actual.isSameCodeAs(HttpStatus.UNPROCESSABLE_ENTITY));
        if (actual.equals(HttpStatus.UNPROCESSABLE_ENTITY) || !actual.isSameCodeAs(HttpStatus.UNPROCESSABLE_ENTITY)) {
            throw new AssertionError("Expected the Spring 7 alias distinction");
        }
    }
}