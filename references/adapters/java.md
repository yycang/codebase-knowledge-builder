# Java Adapter

Use for Java and Kotlin JVM backends.

## Detect

- `pom.xml`, `build.gradle`, `settings.gradle`, `gradlew`
- Spring Boot: `@SpringBootApplication`
- Spring MVC: `@RestController`, `@Controller`, `@RequestMapping`, `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping`, `@PatchMapping`
- JPA/Hibernate: `@Entity`, `@Table`, `@Column`, `JpaRepository`
- MyBatis: `@Mapper`, `*Mapper.xml`
- Flyway/Liquibase: `db/migration`, `changelog`, `liquibase`

## Read Order

1. build file and application config
2. application bootstrap
3. controllers
4. request/response DTOs
5. services
6. repositories/mappers
7. entities and migrations
8. tests

## Notes

- Controller annotations are strong route evidence.
- DTO names alone are not enough for response contracts; verify fields.
- MyBatis XML can be the best source for table usage.

